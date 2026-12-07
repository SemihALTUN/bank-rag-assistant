import json
from pathlib import Path

from src.evaluation.metrics import (
    abstention_scores, best_threshold, first_hit_rank, hit_at_k, is_relevant, mrr, sweep_thresholds,
)

EXPECTED = [{"file": "bddk_kredi-kartlari-yonetmeligi.pdf", "pages": [7]}]


def chunk(file: str, page: int) -> dict:
    return {"file": file, "page": page}


def test_relevant_allows_one_page_tolerance():
    assert is_relevant(chunk("bddk_kredi-kartlari-yonetmeligi.pdf", 8), EXPECTED)
    assert not is_relevant(chunk("bddk_kredi-kartlari-yonetmeligi.pdf", 10), EXPECTED)
    assert not is_relevant(chunk("akbank_kredi-karti_2026-10.pdf", 7), EXPECTED)


def test_first_hit_rank():
    results = [chunk("x.pdf", 1), chunk("bddk_kredi-kartlari-yonetmeligi.pdf", 7)]
    assert first_hit_rank(results, EXPECTED) == 2
    assert first_hit_rank([chunk("x.pdf", 1)], EXPECTED) is None


def test_hit_at_k_and_mrr():
    ranks = [1, 3, None, 2]
    assert hit_at_k(ranks, 1) == 0.25
    assert hit_at_k(ranks, 3) == 0.75
    assert round(mrr(ranks), 3) == round((1 + 1 / 3 + 0 + 0.5) / 4, 3)


def test_threshold_sweep_picks_best_separation():
    rows = [{"answerable": True, "top_score": 0.9}, {"answerable": True, "top_score": 0.2},
            {"answerable": False, "top_score": 0.05}, {"answerable": False, "top_score": 0.01}]
    assert abstention_scores(rows, 0.1)["accuracy"] == 1.0
    assert best_threshold(sweep_thresholds(rows, [0.0, 0.1, 0.5]))["threshold"] == 0.1


def test_question_set_is_well_formed():
    path = Path(__file__).resolve().parent.parent / "eval" / "questions.jsonl"
    questions = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    raw = Path(__file__).resolve().parent.parent / "data" / "raw"
    assert len(questions) == 40
    assert len({q["id"] for q in questions}) == 40
    for q in questions:
        assert q["reference"]
        if q["answerable"]:
            assert q["expected"], q["id"]
            for target in q["expected"]:
                assert (raw / target["file"]).exists(), target["file"]
