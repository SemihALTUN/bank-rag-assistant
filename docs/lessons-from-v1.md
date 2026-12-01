# Lessons from v1 (Sozlesme-RAG-Asistani)

This project builds on my earlier contract-analysis RAG assistant:
https://github.com/SemihALTUN/Sozlesme-RAG-Asistani

## What worked (carry over)

- **Modular layout** — `ingestion/`, `database/`, `chain/`, `utils/`. Keep this separation.
- **PDF loading + recursive chunking** (`chunk_size=1000`, `overlap=200`) as a baseline to compare against.
- **Structured analysis idea** — asking the LLM for a JSON risk summary of a document.
- **Returning source documents** with each answer.
- **Voice I/O** (`SpeechRecognition` + `gTTS`) — reusable later for the voice-agent project.

## What was missing or broken

| # | Issue in v1 | Impact |
|---|---|---|
| 1 | `main.py` calls `get_rag_chain()` without the required `vector_db_path` argument | CLI entry point crashes |
| 2 | Embedding model `all-MiniLM-L6-v2` is English-only | Weak retrieval on Turkish text |
| 3 | `chroma_db/` is committed and a new DB folder is created on every upload | Repo bloat, stale data |
| 4 | `requirements.txt` is saved as UTF-16 | `pip install -r` can fail on clean machines |
| 5 | Risk analysis only reads the first 2,000 characters | Most of the document is ignored |
| 6 | JSON parsed by string replacement; on failure returns a silent "risk score 0" | Errors are hidden from the user |
| 7 | Pure vector search, `k=3`, no reranking | Misses exact terms (article numbers, fees) |
| 8 | Sources shown as the first 100 characters, no page number | Answers are hard to verify |
| 9 | Document text is sent to a cloud LLM (Gemini) | Not acceptable for banking data |
| 10 | No tests, no evaluation, single commit | No way to prove quality |

## What v2 does differently

1. **Local open-source LLM** (Qwen via Ollama) — no customer data leaves the machine.
2. **Multilingual embeddings** suited to Turkish (e.g. `BAAI/bge-m3` or `intfloat/multilingual-e5`).
3. **pgvector + hybrid search** (BM25 + vector) with **reranking**.
4. **Citations with document name, article and page.**
5. **Structured outputs** validated with Pydantic instead of string cleanup; errors are surfaced, not hidden.
6. **PII masking** (TCKN, IBAN, phone) and **prompt-injection** checks.
7. **Evaluation set** (40 questions) scored with RAGAS — results published in the README.
8. **pytest + GitHub Actions + Docker Compose**, small commits, feature branches and PRs.
