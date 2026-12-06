"""Ask the assistant from the terminal (full pipeline, same as the API).

Usage: python scripts/ask.py "Kredi kartı yıllık aidatı iade edilir mi?"
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.generation.answer import answer_question  # noqa: E402


def main() -> None:
    result = answer_question(" ".join(sys.argv[1:]))
    if result["pii_masked"]:
        print(f"[masked personal data: {', '.join(result['pii_masked'])}]")
    if result["blocked"]:
        print(f"[blocked: {result['block_reason']}]")
    print(f"\n{result['answer']}\n")
    for source in result["sources"]:
        mark = "*" if source["id"] in result.get("cited", []) else " "
        article = f" · Madde {source['article']}" if source["article"] else ""
        print(f" {mark}[{source['id']}] {source['bank']} · {source['document']} · s.{source['page']}{article}")
    print(f"\n({result['latency_ms'] / 1000:.1f}s)   * = cited in the answer")


if __name__ == "__main__":
    main()
