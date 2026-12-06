"""HTTP API for the assistant. Run: uvicorn src.api.main:app --reload"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.generation.answer import answer_question


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=500)


class Source(BaseModel):
    id: int
    bank: str
    document: str
    file: str
    page: int
    article: str | None = None
    score: float | None = None
    text: str


class AskResponse(BaseModel):
    question: str
    answer: str
    confident: bool
    blocked: bool
    block_reason: str | None = None
    pii_masked: list[str] = []
    queries: list[str] = []
    sources: list[Source] = []
    cited: list[int] = []
    latency_ms: int


@asynccontextmanager
async def lifespan(app: FastAPI):
    from src.retrieval.reranker import _model
    _model()  # load the reranker once at startup, not on the first user request
    yield


app = FastAPI(title="Bank RAG Assistant", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server (React UI)
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> dict:
    try:
        return answer_question(request.question)
    except Exception as error:  # e.g. Ollama or the database is not running
        raise HTTPException(status_code=503, detail=f"Assistant unavailable: {type(error).__name__}") from error
