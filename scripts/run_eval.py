"""Evaluate the assistant on eval/questions.jsonl (34 answerable + 6 unanswerable questions).

    python scripts/run_eval.py retrieval   # hit@k, MRR per pipeline stage + threshold sweep (~15 min)
    python scripts/run_eval.py answers     # full answers graded by an LLM judge (~30 min)
    python scripts/run_eval.py report      # rebuild eval/RESULTS.md from saved results

Needs Ollama and the database running, like the API.
"""
import argparse
import json
import sys
import time
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import MIN_RERANK_SCORE  # noqa: E402
from src.evaluation.metrics import (  # noqa: E402
    best_threshold, first_hit_rank, hit_at_k, mrr, sweep_thresholds,
)

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS = ROOT / "eval" / "questions.jsonl"
RESULTS = ROOT / "eval" / "results"
REPORT = ROOT / "eval" / "RESULTS.md"

# Each stage adds one technique, so the table shows what every step contributes.
CONFIGS = {
    "hybrid": {"expand": False, "use_reranker": False},
    "hybrid+rerank": {"expand": False, "use_reranker": True},
    "hybrid+expansion+rerank": {"expand": True, "use_reranker": True},
}
THRESHOLDS = [0.0, 0.01, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.5]


def load_questions() -> list[dict]:
    with QUESTIONS.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def save(name: str, data: dict) -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load(name: str) -> dict | None:
    path = RESULTS / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def run_retrieval(questions: list[dict]) -> None:
    from src.retrieval.retriever import retrieve

    summary, rows = {}, {}
    for name, options in CONFIGS.items():
        ranks, latencies = [], []
        for i, q in enumerate(questions, 1):
            start = time.time()
            out = retrieve(q["question"], top_k=5, **options)
            latencies.append(time.time() - start)
            results = out["results"]
            top_score = results[0].get("rerank_score", 0.0) if results else 0.0
            rank = first_hit_rank(results, q["expected"]) if q["answerable"] else None
            if q["answerable"]:
                ranks.append(rank)
            rows.setdefault(q["id"], {"question": q["question"], "answerable": q["answerable"]})[name] = {
                "rank": rank, "top_score": round(top_score, 4),
                "top5": [f"{r['file']} s.{r['page']}" for r in results],
            }
            print(f"[{name}] {i}/{len(questions)} {q['id']} rank={rank} top={top_score:.3f}")
        summary[name] = {
            "hit@1": round(hit_at_k(ranks, 1), 3), "hit@3": round(hit_at_k(ranks, 3), 3),
            "hit@5": round(hit_at_k(ranks, 5), 3), "mrr": round(mrr(ranks), 3),
            "median_latency_s": round(median(latencies), 1),
        }
        print(name, summary[name])

    full = "hybrid+expansion+rerank"
    score_rows = [{"answerable": r["answerable"], "top_score": r[full]["top_score"]} for r in rows.values()]
    sweep = sweep_thresholds(score_rows, THRESHOLDS)
    save("retrieval", {"summary": summary, "threshold_sweep": sweep, "best_threshold": best_threshold(sweep),
                       "current_threshold": MIN_RERANK_SCORE, "questions": rows})


def run_answers(questions: list[dict]) -> None:
    from src.evaluation.judge import judge
    from src.generation.answer import answer_question

    rows = []
    for i, q in enumerate(questions, 1):
        out = answer_question(q["question"])
        row = {"id": q["id"], "question": q["question"], "answerable": q["answerable"], "answer": out["answer"],
               "confident": out["confident"], "latency_s": round(out["latency_ms"] / 1000, 1),
               "cited": out.get("cited", [])}
        if q["answerable"] and out["confident"]:
            row["judge"] = judge(q["question"], q["reference"], out["answer"], out["sources"])
        rows.append(row)
        print(f"{i}/{len(questions)} {q['id']} confident={out['confident']} "
              f"judge={row.get('judge', {}).get('correctness')} {row['latency_s']}s")

    answerable = [r for r in rows if r["answerable"]]
    unanswerable = [r for r in rows if not r["answerable"]]
    judged = [r["judge"] for r in answerable if "judge" in r]
    summary = {
        "answered": f"{sum(r['confident'] for r in answerable)}/{len(answerable)}",
        "correct (2/2)": f"{sum(j['correctness'] == 2 for j in judged)}/{len(answerable)}",
        "partly correct (1/2)": f"{sum(j['correctness'] == 1 for j in judged)}/{len(answerable)}",
        "mean correctness (0-2)": round(mean(j["correctness"] for j in judged), 2) if judged else 0,
        "faithful to sources": f"{sum(j['faithful'] for j in judged)}/{len(judged)}",
        "answers with a citation": f"{sum(bool(r['cited']) for r in answerable if r['confident'])}/"
                                   f"{sum(r['confident'] for r in answerable)}",
        "correct refusals": f"{sum(not r['confident'] for r in unanswerable)}/{len(unanswerable)}",
        "median latency (s)": median(r["latency_s"] for r in rows),
    }
    print(summary)
    save("answers", {"summary": summary, "questions": rows})


def table(header: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def write_report() -> None:
    parts = ["# Evaluation results", "",
             f"Set: `eval/questions.jsonl`, {len(load_questions())} questions written from the source PDFs "
             "(34 answerable with the expected document and page, 6 that the documents cannot answer).", ""]
    retrieval = load("retrieval")
    if retrieval:
        s = retrieval["summary"]
        parts += ["## Retrieval (34 answerable questions)", "",
                  "A hit means a top-k chunk comes from the expected PDF, within one page of the clause.", "",
                  table(["Pipeline", "Hit@1", "Hit@3", "Hit@5", "MRR", "Median latency"],
                        [[n, v["hit@1"], v["hit@3"], v["hit@5"], v["mrr"], f"{v['median_latency_s']} s"]
                         for n, v in s.items()]), "",
                  "## Confidence threshold (all 40 questions)", "",
                  "Below the threshold the assistant says it found no answer instead of guessing.", "",
                  table(["Threshold", "Answerable answered", "Unanswerable refused", "Accuracy"],
                        [[t["threshold"], f"{t['answer_rate']:.0%}", f"{t['refusal_rate']:.0%}",
                          f"{t['accuracy']:.0%}"] for t in retrieval["threshold_sweep"]]), "",
                  f"Current setting: `MIN_RERANK_SCORE={retrieval['current_threshold']}` · "
                  f"best on this set: `{retrieval['best_threshold']['threshold']}`.", ""]
    answers = load("answers")
    if answers:
        parts += ["## Answers (LLM-as-judge)", "",
                  "Judge: the same local Qwen3 8B, temperature 0, comparing each answer with a hand-written "
                  "reference. Useful for comparing versions, not an absolute score.", "",
                  table(["Metric", "Value"], [[k, v] for k, v in answers["summary"].items()]), ""]
        misses = [r for r in answers["questions"] if r.get("judge", {}).get("correctness", 2) < 2]
        if misses:
            parts += ["### Not fully correct", ""]
            parts += [f"- **{r['id']}** {r['question']} → {r['judge']['reason']}" for r in misses]
            parts.append("")
    REPORT.write_text("\n".join(parts), encoding="utf-8")
    print(f"Wrote {REPORT.relative_to(ROOT)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=["retrieval", "answers", "report"])
    parser.add_argument("--limit", type=int, help="only the first N questions (quick check)")
    args = parser.parse_args()
    questions = load_questions()[: args.limit]
    if args.mode == "retrieval":
        run_retrieval(questions)
    elif args.mode == "answers":
        run_answers(questions)
    write_report()


if __name__ == "__main__":
    main()
