from src.ingestion.chunker import Chunk
from src.ingestion.dedup import deduplicate, jaccard, shingles
from src.retrieval.query_expansion import parse_queries
from src.retrieval.reranker import rerank
from src.retrieval.retriever import interleave

CLAUSE = ("Banka, kredi kartı yıllık ücretini her yıl kart hesabına borç kaydeder ve "
          "müşteri bu ücreti hesap kesim tarihinde öder.")


def test_deduplicate_removes_near_copies_from_same_bank():
    chunks = [
        Chunk(CLAUSE, {"source": "akbank"}),
        Chunk(CLAUSE + " Ek madde.", {"source": "akbank"}),  # almost the same text
        Chunk("Vadeli hesap 12 ayda bir temdit edilir ve faiz vade sonunda ödenir.", {"source": "akbank"}),
    ]
    kept, removed = deduplicate(chunks)
    assert removed == 1
    assert len(kept) == 2


def test_deduplicate_keeps_same_text_from_different_banks():
    chunks = [Chunk(CLAUSE, {"source": "akbank"}), Chunk(CLAUSE, {"source": "isbank"})]
    kept, removed = deduplicate(chunks)
    assert removed == 0


def test_jaccard_bounds():
    a = shingles(CLAUSE)
    assert jaccard(a, a) == 1.0
    assert jaccard(a, shingles("tamamen farklı bir cümle burada yer alıyor ve hiç ortak yok")) == 0.0


def test_parse_queries_handles_good_and_bad_output():
    assert parse_queries('{"queries": ["kredili mevduat hesabı", "  ", "yetersiz bakiye"]}', 3) == [
        "kredili mevduat hesabı", "yetersiz bakiye"]
    assert parse_queries("not json", 3) == []
    assert parse_queries('{"queries": ["a", "b", "c", "d"]}', 2) == ["a", "b"]


class FakeModel:
    """Scores by keyword so the test runs without downloading the real model."""

    def predict(self, pairs):
        return [1.0 if "yıllık ücret" in text else 0.1 for _, text in pairs]


def test_rerank_moves_answering_chunk_to_top():
    candidates = [
        {"id": 1, "text": "Kredi kartı, nakit kullanmaksızın alışveriş sağlar."},
        {"id": 2, "text": "Kart yıllık ücret tahsil edilemezse iptal edilir."},
    ]
    top = rerank("aidat iade edilir mi?", candidates, top_k=1, model=FakeModel())
    assert top[0]["id"] == 2
    assert top[0]["rerank_score"] == 1.0


def test_interleave_mixes_queries_and_caps_pool():
    a = [{"id": 1}, {"id": 2}, {"id": 3}]
    b = [{"id": 2}, {"id": 4}]
    assert [r["id"] for r in interleave([a, b], limit=3)] == [1, 2, 4]
