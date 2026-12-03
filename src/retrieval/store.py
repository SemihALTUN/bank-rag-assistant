"""PostgreSQL + pgvector storage with hybrid (keyword + semantic) search."""
import json
import re

import psycopg

from src.config import DATABASE_URL, EMBED_DIM

SCHEMA = f"""
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS chunks (
    id        INTEGER PRIMARY KEY,
    text      TEXT NOT NULL,
    metadata  JSONB NOT NULL,
    embedding VECTOR({EMBED_DIM}) NOT NULL,
    tsv       TSVECTOR GENERATED ALWAYS AS (to_tsvector('turkish', text)) STORED
);

CREATE INDEX IF NOT EXISTS chunks_embedding_idx ON chunks USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS chunks_tsv_idx ON chunks USING gin (tsv);
"""


def connect() -> psycopg.Connection:
    return psycopg.connect(DATABASE_URL)


def to_pgvector(vector: list[float]) -> str:
    return "[" + ",".join(f"{x:.6f}" for x in vector) + "]"


def create_schema(conn: psycopg.Connection) -> None:
    conn.execute(SCHEMA)
    conn.commit()


def insert_chunks(conn: psycopg.Connection, records: list[dict], vectors: list[list[float]]) -> None:
    with conn.cursor() as cur:
        for record, vector in zip(records, vectors):
            metadata = {k: v for k, v in record.items() if k not in ("id", "text")}
            cur.execute(
                """
                INSERT INTO chunks (id, text, metadata, embedding)
                VALUES (%s, %s, %s, %s::vector)
                ON CONFLICT (id) DO UPDATE
                SET text = EXCLUDED.text, metadata = EXCLUDED.metadata, embedding = EXCLUDED.embedding
                """,
                (record["id"], record["text"], json.dumps(metadata, ensure_ascii=False), to_pgvector(vector)),
            )
    conn.commit()


def semantic_search(conn: psycopg.Connection, query_vector: list[float], k: int = 20) -> list[tuple]:
    """Nearest chunks by cosine distance (smaller = more similar)."""
    return conn.execute(
        """
        SELECT id, text, metadata, embedding <=> %s::vector AS distance
        FROM chunks ORDER BY distance LIMIT %s
        """,
        (to_pgvector(query_vector), k),
    ).fetchall()


def to_or_query(question: str) -> str:
    """'Kredi kartı aidatı?' -> 'Kredi | kartı | aidatı' (any word may match)."""
    words = re.findall(r"\w+", question)
    return " | ".join(words)


def keyword_search(conn: psycopg.Connection, question: str, k: int = 20) -> list[tuple]:
    """Full-text search with Turkish stemming; catches exact terms like fees or article numbers."""
    query = to_or_query(question)
    if not query:
        return []
    return conn.execute(
        """
        SELECT id, text, metadata, ts_rank_cd(tsv, to_tsquery('turkish', %s)) AS score
        FROM chunks
        WHERE tsv @@ to_tsquery('turkish', %s)
        ORDER BY score DESC LIMIT %s
        """,
        (query, query, k),
    ).fetchall()


def reciprocal_rank_fusion(result_lists: list[list[int]], k: int = 60) -> list[tuple[int, float]]:
    """Merge ranked id lists: score = sum(1 / (k + rank)). Items ranked high in either list win."""
    scores: dict[int, float] = {}
    for results in result_lists:
        for rank, item_id in enumerate(results, start=1):
            scores[item_id] = scores.get(item_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda pair: pair[1], reverse=True)


def hybrid_search(conn: psycopg.Connection, question: str, query_vector: list[float], top_k: int = 5) -> list[dict]:
    semantic = semantic_search(conn, query_vector)
    keyword = keyword_search(conn, question)
    rows = {row[0]: row for row in semantic + keyword}
    fused = reciprocal_rank_fusion([[r[0] for r in semantic], [r[0] for r in keyword]])
    results = []
    for chunk_id, score in fused[:top_k]:
        _, text, metadata, _ = rows[chunk_id]
        results.append({"id": chunk_id, "score": round(score, 4), "text": text, **metadata})
    return results
