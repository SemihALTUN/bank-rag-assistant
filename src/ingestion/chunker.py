"""Split cleaned pages into chunks for retrieval.

Two strategies:
- size-based (baseline, same idea as v1: ~1000 chars with 200 overlap)
- article-based for BDDK regulations ("MADDE 5 –" / "MADDE 5-")
"""
import re
from dataclasses import dataclass, field

from src.ingestion.loader import Page

ARTICLE_START = re.compile(r"(?m)^\s*(MADDE\s+(\d+[A-Z]?))\s*[–-]")


@dataclass
class Chunk:
    text: str
    metadata: dict = field(default_factory=dict)


def split_by_size(text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    """Greedy split on line boundaries; consecutive chunks share ~`overlap` characters."""
    lines = text.splitlines()
    chunks, current = [], ""
    for line in lines:
        if current and len(current) + len(line) + 1 > chunk_size:
            chunks.append(current.strip())
            tail = current[-overlap:]  # carry the tail into the next chunk...
            cut = tail.find(" ")
            current = tail[cut + 1:] if cut != -1 else tail  # ...starting at a whole word
        current += line + "\n"
    if current.strip():
        chunks.append(current.strip())
    return chunks


def chunk_pages_by_size(pages: list[Page], chunk_size: int = 1000, overlap: int = 200) -> list[Chunk]:
    chunks = []
    for page in pages:
        for part in split_by_size(page.text, chunk_size, overlap):
            chunks.append(Chunk(text=part, metadata=dict(page.metadata)))
    return chunks


def chunk_regulation_by_article(pages: list[Page]) -> list[Chunk]:
    """Join the pages of one regulation and cut it at every 'MADDE n'."""
    if not pages:
        return []
    full_text, page_starts = "", []
    for page in pages:
        page_starts.append((len(full_text), page.metadata["page"]))
        full_text += page.text + "\n"

    def page_at(offset: int) -> int:
        current = page_starts[0][1]
        for start, number in page_starts:
            if start <= offset:
                current = number
        return current

    matches = list(ARTICLE_START.finditer(full_text))
    chunks = []
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(full_text)
        text = full_text[match.start():end].strip()
        meta = {**pages[0].metadata, "page": page_at(match.start()), "article": match.group(2)}
        # Very long articles are split again so no chunk is huge.
        for part in split_by_size(text, chunk_size=1500, overlap=200):
            chunks.append(Chunk(text=part, metadata=dict(meta)))
    return chunks
