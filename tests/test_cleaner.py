from src.ingestion.chunker import ARTICLE_START, split_by_size
from src.ingestion.cleaner import clean_text, is_garbled


def test_removes_watermark_and_page_numbers():
    raw = "ÖRNEKTİR\n2\nKredi kartı aidatı yıllık alınır.\n2 / 22"
    assert clean_text(raw) == "Kredi kartı aidatı yıllık alınır."


def test_fixes_broken_word():
    assert clean_text("ilgili Y önetmelik") == "ilgili Yönetmelik"


def test_detects_garbled_line():
    assert is_garbled("B^^^B8[;r%oz3jC!je2~gB^^^B")
    assert is_garbled("D4\x15A[e")  # control character from a broken font
    assert not is_garbled("Müşteri, sözleşmenin bir örneğini şubeden alabilir.")


def test_article_pattern_matches_both_dash_styles():
    text = "MADDE 1 – (1) Amaç...\nMADDE 2- (1) Kapsam..."
    assert [m.group(2) for m in ARTICLE_START.finditer(text)] == ["1", "2"]


def test_split_by_size_respects_limit():
    text = "\n".join(["satır " * 20] * 30)
    chunks = split_by_size(text, chunk_size=500, overlap=100)
    assert len(chunks) > 1
    assert all(len(c) <= 500 + 200 for c in chunks)
