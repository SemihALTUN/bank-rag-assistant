"""Rewrite everyday questions into banking terms before searching.

Users say "hesabımda para yokken harcama yaparsam"; contracts say
"kredili mevduat hesabı" or "yetersiz bakiye". The LLM bridges that gap.
"""
import json

import ollama

from src.config import CHAT_MODEL, OLLAMA_HOST

_client = ollama.Client(host=OLLAMA_HOST)

PROMPT = """You help search Turkish banking contracts and BDDK regulations.
Rewrite the user's question into {n} short alternative search queries in Turkish.
Use the formal terms these documents would use for THE SAME topic
(for example "aidat" -> "yıllık kart ücreti"). Stay on the question's topic:
do not add other products or concepts the user did not ask about.
Do not answer the question.

Question: {question}"""

SCHEMA = {
    "type": "object",
    "properties": {"queries": {"type": "array", "items": {"type": "string"}}},
    "required": ["queries"],
}


def parse_queries(raw: str, limit: int) -> list[str]:
    """Read the model's JSON; return [] instead of crashing on bad output."""
    try:
        queries = json.loads(raw).get("queries", [])
    except (json.JSONDecodeError, AttributeError):
        return []
    cleaned = [q.strip() for q in queries if isinstance(q, str) and q.strip()]
    return cleaned[:limit]


def expand_query(question: str, n: int = 3) -> list[str]:
    """Return the original question followed by up to `n` rewrites."""
    response = _client.chat(
        model=CHAT_MODEL,
        messages=[{"role": "user", "content": PROMPT.format(n=n, question=question)}],
        format=SCHEMA,  # structured output: the model must return this JSON shape
        think=False,
        options={"temperature": 0},
    )
    rewrites = parse_queries(response["message"]["content"], n)
    return [question] + [q for q in rewrites if q.lower() != question.lower()]
