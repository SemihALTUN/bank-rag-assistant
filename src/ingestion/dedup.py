"""Remove duplicate and near-duplicate chunks.

Banks reuse the same clauses across documents (e.g. Akbank's general and credit card
agreements share whole sections). Duplicates waste retrieval slots and push other
relevant chunks out of the top results.
"""
import re
from collections import defaultdict

from src.ingestion.chunker import Chunk


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def shingles(text: str, size: int = 8) -> set[str]:
    """Overlapping word windows; two texts sharing most windows are near-duplicates."""
    words = normalize(text).split()
    if len(words) <= size:
        return {" ".join(words)}
    return {" ".join(words[i:i + size]) for i in range(len(words) - size + 1)}


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def deduplicate(chunks: list[Chunk], threshold: float = 0.8) -> tuple[list[Chunk], int]:
    """Keep the first chunk of every near-duplicate group. Compared only within the same source."""
    kept: list[Chunk] = []
    kept_shingles: dict[str, list[set[str]]] = defaultdict(list)
    removed = 0
    for chunk in chunks:
        source = chunk.metadata.get("source", "")
        current = shingles(chunk.text)
        if any(jaccard(current, other) >= threshold for other in kept_shingles[source]):
            removed += 1
            continue
        kept.append(chunk)
        kept_shingles[source].append(current)
    return kept, removed
