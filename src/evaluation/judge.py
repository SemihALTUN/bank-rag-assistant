"""LLM-as-judge: grade a generated answer against a reference answer and its sources.

The judge is the same local model (Qwen3 8B), so scores are a consistent signal for
comparing versions of this system, not an absolute measure of quality.
"""
import json

import ollama

from src.config import CHAT_MODEL, OLLAMA_HOST

_client = ollama.Client(host=OLLAMA_HOST)

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "correctness": {"type": "integer", "enum": [0, 1, 2]},
        "faithful": {"type": "boolean"},
        "reason": {"type": "string"},
    },
    "required": ["correctness", "faithful", "reason"],
}

PROMPT = """You are grading a Turkish banking assistant. Be strict and short.

Question: {question}
Reference answer (ground truth): {reference}
Assistant answer: {answer}
Sources the assistant was given:
{sources}

Return JSON:
- correctness: 2 = matches the reference (same facts, conditions kept), 1 = partly correct or missing a key condition, 0 = wrong or no answer
- faithful: true if every claim in the assistant answer is supported by the sources
- reason: one short English sentence"""


def judge(question: str, reference: str, answer: str, sources: list[dict]) -> dict:
    source_text = "\n".join(f"[{s['id']}] {s['text'][:800]}" for s in sources) or "(none)"
    response = _client.chat(
        model=CHAT_MODEL,
        messages=[{"role": "user", "content": PROMPT.format(
            question=question, reference=reference, answer=answer, sources=source_text)}],
        format=JUDGE_SCHEMA,
        think=False,
        options={"temperature": 0},
    )
    return json.loads(response["message"]["content"])
