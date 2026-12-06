import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

import src.api.main as api  # noqa: E402

client = TestClient(api.app)  # no "with": the reranker is not loaded in tests


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_ask_returns_answer(monkeypatch):
    monkeypatch.setattr(api, "answer_question", lambda q: {
        "question": q, "answer": "Cevap [1]", "confident": True, "blocked": False,
        "sources": [], "cited": [1], "latency_ms": 5})
    response = client.post("/ask", json={"question": "Aidat iade edilir mi?"})
    assert response.status_code == 200
    assert response.json()["answer"] == "Cevap [1]"


def test_ask_validates_input():
    assert client.post("/ask", json={"question": "a"}).status_code == 422


def test_ask_reports_backend_failure(monkeypatch):
    def broken(q):
        raise ConnectionError("ollama down")
    monkeypatch.setattr(api, "answer_question", broken)
    assert client.post("/ask", json={"question": "Aidat iade edilir mi?"}).status_code == 503
