"""Pure scoring functions for the evaluation set (no models, no database: easy to unit-test)."""
from statistics import mean

PAGE_TOLERANCE = 1  # a chunk can start one page before or after the clause it contains


def is_relevant(result: dict, expected: list[dict], tolerance: int = PAGE_TOLERANCE) -> bool:
    """A retrieved chunk is relevant if it comes from an expected file, on or next to an expected page."""
    for target in expected:
        if result.get("file") == target["file"] and any(
            abs(int(result.get("page", -99)) - page) <= tolerance for page in target["pages"]
        ):
            return True
    return False


def first_hit_rank(results: list[dict], expected: list[dict]) -> int | None:
    """1-based rank of the first relevant chunk, or None if no chunk is relevant."""
    for rank, result in enumerate(results, start=1):
        if is_relevant(result, expected):
            return rank
    return None


def hit_at_k(ranks: list[int | None], k: int) -> float:
    return mean(1.0 if rank is not None and rank <= k else 0.0 for rank in ranks) if ranks else 0.0


def mrr(ranks: list[int | None]) -> float:
    """Mean reciprocal rank: 1.0 if the right chunk is always first, 0.5 if always second..."""
    return mean(1.0 / rank if rank else 0.0 for rank in ranks) if ranks else 0.0


def abstention_scores(rows: list[dict], threshold: float) -> dict:
    """How well a rerank-score threshold separates answerable from unanswerable questions.

    rows: [{"answerable": bool, "top_score": float}]
    A question is "answered" when its best rerank score is >= threshold.
    """
    answerable = [r for r in rows if r["answerable"]]
    unanswerable = [r for r in rows if not r["answerable"]]
    answered = sum(r["top_score"] >= threshold for r in answerable)
    refused = sum(r["top_score"] < threshold for r in unanswerable)
    return {
        "threshold": threshold,
        "answer_rate": answered / len(answerable) if answerable else 0.0,  # higher is better
        "refusal_rate": refused / len(unanswerable) if unanswerable else 0.0,  # higher is better
        "accuracy": (answered + refused) / len(rows) if rows else 0.0,
    }


def sweep_thresholds(rows: list[dict], thresholds: list[float]) -> list[dict]:
    return [abstention_scores(rows, t) for t in thresholds]


def best_threshold(sweep: list[dict]) -> dict:
    """Highest accuracy; ties go to the lower threshold (fewer wrong refusals)."""
    return max(sweep, key=lambda s: (s["accuracy"], -s["threshold"]))
