<p align="center">
  <img src="docs/assets/logo/bankrag-logo.svg" alt="BankRAG" width="96">
</p>

<h1 align="center">BankRAG — Bank Contract Assistant</h1>

<p align="center">
  Ask questions about Turkish bank contracts and BDDK regulations in plain Turkish.<br>
  Every answer cites the exact document, page and article. Runs fully on a local machine.
</p>

<p align="center">
  <a href="https://github.com/SemihALTUN/bank-rag-assistant/actions/workflows/ci.yml"><img src="https://github.com/SemihALTUN/bank-rag-assistant/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/python-3.10-blue" alt="Python 3.10">
  <img src="https://img.shields.io/badge/LLM-Qwen3%208B%20(local)-4f7464" alt="Local LLM">
</p>

![Demo](docs/assets/demo.gif)

<sub>Demo: the ~20 s wait for the answer is sped up 5×.</sub>

## The problem

Bank contracts are 20–40 page PDFs written in legal language. A customer who wants to know
*"Is the annual card fee refundable?"* or *"How many times the income can my card limit be?"*
has to search several documents and regulations by hand, and a support agent has to do the same.

BankRAG answers these questions in seconds with a citation to the source clause, says
*"I could not find this in the documents"* instead of guessing, and keeps all data on the
machine: no document or question leaves it, which is a hard requirement for banking data.

## Results

Measured on a hand-written set of **40 questions** (`eval/questions.jsonl`): 34 answerable,
each labelled with the expected PDF and page, and 6 that the documents cannot answer.
Full report: [`eval/RESULTS.md`](eval/RESULTS.md).

**Retrieval** — what each technique adds (hit = the right clause is in the top results):

| Pipeline | Hit@1 | Hit@5 | MRR | Median latency |
|---|---|---|---|---|
| Hybrid search (vector + full-text, RRF) | 47% | 76% | 0.58 | 0.1 s |
| + Cross-encoder reranker | 65% | 82% | 0.70 | 5.3 s |
| **+ Query expansion (final)** | **68%** | **85%** | **0.73** | 11.9 s |

**Answers** — graded by an LLM judge against reference answers:

| Metric | Result |
|---|---|
| Answers with a source citation | **34 / 34** |
| Fully correct · partly correct · wrong | 18 · 16 · **0** |
| Claims supported by the cited sources | 29 / 34 |
| Unanswerable questions correctly refused | 4 / 6 |
| Prompt-injection test cases blocked (unit tests) | all, before any model call |
| Median end-to-end latency (RTX 4070 laptop) | 13 s |

"Partly correct" answers usually state the right rule but drop a condition
(see [Known limitations](#known-limitations)).

## How it works

```mermaid
flowchart LR
    Q[Question] --> G1[PII masking<br>+ injection check]
    G1 --> X[Query expansion<br>Qwen3 8B]
    X --> H[Hybrid search<br>pgvector + Turkish FTS]
    H --> F[RRF fusion]
    F --> R[Reranker<br>bge-reranker-v2-m3]
    R -->|score below threshold| N[I could not find this]
    R --> L[Grounded answer<br>Qwen3 8B, cites sources]
    L --> G2[PII masking<br>on the answer]
    G2 --> UI[React UI<br>clickable citations]
```

- **Ingestion** — PDF pages are cleaned (watermarks, page numbers, broken font lines),
  contracts are chunked by size, regulations by article (`MADDE n`), and near-duplicate
  clauses are removed (8-word shingles, Jaccard ≥ 0.8): 1,602 chunks from 14 documents.
- **Hybrid retrieval** — bge-m3 embeddings (HNSW, cosine) plus PostgreSQL Turkish full-text
  search, merged with Reciprocal Rank Fusion. Keyword search catches exact terms such as
  article numbers and fee names that embeddings miss.
- **Query expansion** — the LLM rewrites everyday Turkish (*"hesabımda para yokken"*) into
  banking terms (*"kredili mevduat hesabı"*) before searching.
- **Reranking + confidence threshold** — a multilingual cross-encoder re-orders the top 20
  candidates; if the best score is below `MIN_RERANK_SCORE` the assistant refuses to answer.
  The threshold was chosen with a sweep on the eval set.
- **Grounded generation** — sources are passed inside `<documents>` tags with numbered ids;
  the prompt requires a citation for every claim and forbids conclusions the text does not state.
- **Guardrails** — Turkish ID numbers (with checksum), IBANs, card numbers (Luhn), phone
  numbers and e-mails are masked in both the question and the answer; rule-based prompt-injection
  detection in Turkish and English.

## Data

14 public PDFs: credit card, current account, consumer loan and overdraft contracts from
**Akbank, Garanti BBVA, İş Bankası and Ziraat Bankası**, plus three **BDDK** regulations
(credit cards, lending, information systems). Sources are listed in [`data/sources.csv`](data/sources.csv).

## Quick start

Requirements: Python 3.10, Node 22, Docker, [Ollama](https://ollama.com).

```bash
ollama pull qwen3:8b && ollama pull bge-m3

docker compose up -d db                       # PostgreSQL + pgvector on port 5433
python -m venv .venv && .venv/Scripts/activate  # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python scripts/build_chunks.py                # PDFs -> cleaned, deduplicated chunks
python scripts/index_chunks.py                # chunks -> embeddings in pgvector

uvicorn src.api.main:app                      # API on :8000
cd frontend && npm install && npm run dev     # UI on http://localhost:5173
```

Or run the whole app in containers (Ollama stays on the host for GPU access):

```bash
docker compose --profile app up -d --build    # http://localhost:8080
```

Evaluate: `python scripts/run_eval.py retrieval` and `python scripts/run_eval.py answers`.

## API

```http
POST /ask
{"question": "Kredi kartı limiti gelirin kaç katı olabilir?"}
```

Returns the answer, `confident` / `blocked` flags, masked PII types, the expanded queries,
the sources (bank, document, page, article, rerank score, text), the cited source ids and latency.

## Known limitations

- **Dropped conditions.** The 8B model sometimes turns a conditional rule into a general one.
  Example: a clause says certain fees are not refunded *in case of withdrawal (cayma)*; the
  answer can drop that condition. A stricter prompt reduced but did not remove it. A larger
  model or a verification step would help.
- **Questions about other banks.** *"Yapı Kredi card fee?"* scores high on generic fee clauses,
  so it is answered from other banks' contracts instead of being refused (1 of the 2 missed refusals).
- **Latency.** The reranker runs on CPU because Qwen uses most of the 8 GB GPU memory;
  query expansion adds a second LLM call. Streaming the answer would improve the experience.
- **The judge is the same model** that writes the answers, so answer scores are best read as a
  comparison between versions, not an absolute measure.

## Tech stack

**AI/ML:** Qwen3 8B and bge-m3 via Ollama, bge-reranker-v2-m3 (sentence-transformers), RAG,
hybrid search, RRF, LLM-as-judge evaluation · **Backend:** Python, FastAPI, Pydantic,
PostgreSQL + pgvector · **Frontend:** React, TypeScript, Vite · **DevOps:** Docker Compose,
GitHub Actions, pytest

## Project structure

```
src/
  ingestion/    load, clean, chunk and deduplicate PDFs
  retrieval/    embeddings, pgvector store, query expansion, reranker, retriever
  generation/   grounded answer generation
  guardrails/   PII masking, prompt-injection detection
  evaluation/   metrics and LLM judge
  api/          FastAPI app
scripts/        build_chunks, index_chunks, search, ask, run_eval
eval/           question set and results
frontend/       React UI
tests/          unit tests (run in CI)
docs/           lessons from v1, assets
```

This is v2 of my earlier [contract RAG assistant](https://github.com/SemihALTUN/Sozlesme-RAG-Asistani);
what changed and why is in [`docs/lessons-from-v1.md`](docs/lessons-from-v1.md).

---

Built by [Semih Altun](https://www.linkedin.com/in/semiihaltun). Answers are based only on the
loaded documents and are not legal or financial advice.
