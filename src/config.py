"""Central settings. Override any value with an environment variable."""
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://rag:rag@localhost:5433/bankrag")
OLLAMA_HOST = os.getenv("BANKRAG_OLLAMA_HOST", "http://127.0.0.1:11434")
EMBED_MODEL = os.getenv("EMBED_MODEL", "bge-m3")
EMBED_DIM = 1024  # bge-m3 output size
CHAT_MODEL = os.getenv("CHAT_MODEL", "qwen3:8b")
RERANK_MODEL = os.getenv("RERANK_MODEL", "BAAI/bge-reranker-v2-m3")
# Below this rerank score no chunk really answers the question -> say "not found" instead of guessing
MIN_RERANK_SCORE = float(os.getenv("MIN_RERANK_SCORE", "0.1"))
