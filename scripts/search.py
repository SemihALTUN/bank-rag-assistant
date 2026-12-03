"""Try the retriever from the terminal.

Usage: python scripts/search.py "Kredi kartı yıllık aidatı ne zaman alınır?" [--mode hybrid|semantic|keyword]
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.retrieval.embedder import embed_one  # noqa: E402
from src.retrieval.store import connect, hybrid_search, keyword_search, semantic_search  # noqa: E402


def show(rank: int, text: str, meta: dict, score: float) -> None:
    where = f"{meta['file']} · p.{meta['page']}"
    if meta.get("article"):
        where += f" · Madde {meta['article']}"
    preview = " ".join(text.split())[:220]
    print(f"\n#{rank}  [{score:.4f}]  {where}\n    {preview}...")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--mode", choices=["hybrid", "semantic", "keyword"], default="hybrid")
    parser.add_argument("-k", type=int, default=5)
    args = parser.parse_args()

    with connect() as conn:
        if args.mode == "keyword":
            for i, (_, text, meta, score) in enumerate(keyword_search(conn, args.question, args.k), 1):
                show(i, text, meta, score)
            return
        vector = embed_one(args.question)
        if args.mode == "semantic":
            for i, (_, text, meta, dist) in enumerate(semantic_search(conn, vector, args.k), 1):
                show(i, text, meta, 1 - dist)  # cosine similarity
            return
        for i, r in enumerate(hybrid_search(conn, args.question, vector, args.k), 1):
            show(i, r["text"], r, r["score"])


if __name__ == "__main__":
    main()
