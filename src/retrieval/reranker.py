"""Re-order retrieved chunks with a cross-encoder (bge-reranker-v2-m3).

Embedding search asks "is this chunk about the same topic?".
A cross-encoder reads the question and the chunk together and asks
"does this chunk answer the question?" - slower, but much more precise.
"""
from functools import lru_cache

from src.config import RERANK_MODEL


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import CrossEncoder  # heavy import, load only when needed
    return CrossEncoder(RERANK_MODEL, max_length=512)  # longer chunks are truncated: faster, same quality


def rerank(question: str, candidates: list[dict], top_k: int = 5, model=None) -> list[dict]:
    """Score every candidate against the question and return the best `top_k`."""
    if not candidates:
        return []
    scorer = model or _model()
    scores = scorer.predict([(question, c["text"]) for c in candidates])
    for candidate, score in zip(candidates, scores):
        candidate["rerank_score"] = round(float(score), 4)
    return sorted(candidates, key=lambda c: c["rerank_score"], reverse=True)[:top_k]
