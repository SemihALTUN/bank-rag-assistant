"""Embed data/processed/chunks.jsonl with bge-m3 and store it in PostgreSQL (pgvector)."""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.retrieval.embedder import embed  # noqa: E402
from src.retrieval.store import connect, create_schema, insert_chunks  # noqa: E402

CHUNKS_FILE = ROOT / "data" / "processed" / "chunks.jsonl"


def main() -> None:
    records = [json.loads(line) for line in CHUNKS_FILE.open(encoding="utf-8")]
    print(f"Embedding {len(records)} chunks with bge-m3...")
    start = time.time()
    vectors = embed([r["text"] for r in records])
    print(f"Done in {time.time() - start:.0f}s")

    with connect() as conn:
        create_schema(conn)
        conn.execute("TRUNCATE chunks")  # rebuild from scratch so removed chunks don't linger
        insert_chunks(conn, records, vectors)
        count = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
    print(f"Stored {count} chunks in PostgreSQL")


if __name__ == "__main__":
    main()
