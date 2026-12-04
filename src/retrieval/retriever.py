"""Full retrieval pipeline: query expansion -> hybrid search -> rerank."""
from src.config import MIN_RERANK_SCORE
from src.retrieval.embedder import embed
from src.retrieval.query_expansion import expand_query
from src.retrieval.reranker import rerank
from src.retrieval.store import connect, hybrid_search


def interleave(result_lists: list[list[dict]], limit: int) -> list[dict]:
    """Take results round-robin (1st of each query, then 2nd...) without duplicates, up to `limit`."""
    pool, seen = [], set()
    for rank in range(max((len(r) for r in result_lists), default=0)):
        for results in result_lists:
            if rank < len(results) and results[rank]["id"] not in seen:
                seen.add(results[rank]["id"])
                pool.append(results[rank])
                if len(pool) == limit:
                    return pool
    return pool


def retrieve(question: str, top_k: int = 5, expand: bool = True, use_reranker: bool = True,
             per_query: int = 10, max_candidates: int = 20) -> dict:
    queries = expand_query(question) if expand else [question]
    vectors = embed(queries, quiet=True)

    with connect() as conn:
        per_query_results = [hybrid_search(conn, q, v, top_k=per_query) for q, v in zip(queries, vectors)]
    pool = interleave(per_query_results, max_candidates)  # cap the pool: reranking is the slow step

    results = rerank(question, pool, top_k) if use_reranker else pool[:top_k]
    confident = bool(results) and (not use_reranker or results[0]["rerank_score"] >= MIN_RERANK_SCORE)
    return {"queries": queries, "candidates": len(pool), "results": results, "confident": confident}
