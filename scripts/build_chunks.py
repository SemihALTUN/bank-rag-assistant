"""Load all PDFs in data/raw, clean them, chunk them and save to data/processed/chunks.jsonl."""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.ingestion.chunker import chunk_pages_by_size, chunk_regulation_by_article  # noqa: E402
from src.ingestion.cleaner import clean_text  # noqa: E402
from src.ingestion.dedup import deduplicate  # noqa: E402
from src.ingestion.loader import load_directory  # noqa: E402

RAW_DIR = ROOT / "data" / "raw"
OUT_FILE = ROOT / "data" / "processed" / "chunks.jsonl"


def main() -> None:
    pages = load_directory(RAW_DIR)
    for page in pages:
        page.text = clean_text(page.text)
    pages = [p for p in pages if p.text]  # drop pages that became empty

    by_file = defaultdict(list)
    for page in pages:
        by_file[page.metadata["file"]].append(page)

    chunks = []
    for file_pages in by_file.values():
        if file_pages[0].metadata["doc_type"] == "regulation":
            chunks.extend(chunk_regulation_by_article(file_pages))
        else:
            chunks.extend(chunk_pages_by_size(file_pages))

    chunks, removed = deduplicate(chunks)

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUT_FILE.open("w", encoding="utf-8") as f:
        for i, chunk in enumerate(chunks):
            record = {"id": i, "text": chunk.text, **chunk.metadata}
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    counts = Counter(c.metadata["file"] for c in chunks)
    lengths = [len(c.text) for c in chunks]
    print(f"Pages: {len(pages)} | Chunks: {len(chunks)} (removed {removed} duplicates) | Avg length: {sum(lengths) // len(lengths)} chars")
    for name, count in sorted(counts.items()):
        print(f"  {name:45} {count:4} chunks")
    print(f"Saved to {OUT_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
