"""Load PDF files page by page and attach source metadata."""
from dataclasses import dataclass, field
from pathlib import Path

from pypdf import PdfReader


@dataclass
class Page:
    text: str
    metadata: dict = field(default_factory=dict)


def parse_file_name(path: Path) -> dict:
    """Read metadata from names like 'akbank_kredi-karti_2026-10.pdf'."""
    parts = path.stem.split("_")
    source = parts[0]
    return {
        "file": path.name,
        "source": source,  # bank name or "bddk"
        "doc": parts[1] if len(parts) > 1 else path.stem,
        "version": parts[2] if len(parts) > 2 else None,
        "doc_type": "regulation" if source == "bddk" else "contract",
    }


def load_pdf(path: Path) -> list[Page]:
    """Return one Page per PDF page, with 1-based page numbers."""
    reader = PdfReader(str(path))
    base = parse_file_name(path)
    pages = []
    for number, pdf_page in enumerate(reader.pages, start=1):
        text = pdf_page.extract_text() or ""
        pages.append(Page(text=text, metadata={**base, "page": number}))
    return pages


def load_directory(directory: Path) -> list[Page]:
    pages = []
    for path in sorted(directory.glob("*.pdf")):
        pages.extend(load_pdf(path))
    return pages
