"""Try the retriever from the terminal.

Usage: python scripts/search.py "Kredi kartı yıllık aidatı ne zaman alınır?" [--mode full|rerank|hybrid|semantic|keyword]

  full    = query expansion + hybrid search + reranking (default)
  rerank  = hybrid search + reranking
  hybrid  = semantic + keyword (RRF)
"""
import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.retrieval.embedder import embed_one  # noqa: E402
from src.retrieval.retriever import retrieve  # noqa: E402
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
    parser.add_argument("--mode", choices=["full", "rerank", "hybrid", "semantic", "keyword"], default="full")
    parser.add_argument("-k", type=int, default=5)
    args = parser.parse_args()

    if args.mode in ("full", "rerank"):
        start = time.time()
        out = retrieve(args.question, top_k=args.k, expand=args.mode == "full")
        if len(out["queries"]) > 1:
            print("Expanded queries:")
            for q in out["queries"][1:]:
                print(f"  - {q}")
        print(f"Reranked {out['candidates']} candidates in {time.time() - start:.1f}s")
        if not out["confident"]:
            print("!! Low confidence: no chunk clearly answers this question. The assistant should say so instead of guessing.")
        for i, r in enumerate(out["results"], 1):
            show(i, r["text"], r, r["rerank_score"])
        return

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
