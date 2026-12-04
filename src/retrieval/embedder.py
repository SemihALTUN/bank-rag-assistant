"""Turn text into vectors with a local multilingual model (bge-m3 via Ollama)."""
import time

import ollama

from src.config import EMBED_MODEL, OLLAMA_HOST

_client = ollama.Client(host=OLLAMA_HOST)


def _embed_batch(batch: list[str], retries: int = 3) -> list[list[float]]:
    for attempt in range(1, retries + 1):
        try:
            return _client.embed(model=EMBED_MODEL, input=batch, keep_alive="10m")["embeddings"]
        except Exception as error:  # includes dropped connections, not only API errors
            if attempt == retries:
                raise
            print(f"  retry {attempt}/{retries - 1} after error: {error}")
            time.sleep(3 * attempt)


def embed(texts: list[str], batch_size: int = 8, quiet: bool = False) -> list[list[float]]:
    vectors = []
    for start in range(0, len(texts), batch_size):
        vectors.extend(_embed_batch(texts[start:start + batch_size]))
        done = min(start + batch_size, len(texts))
        if not quiet and (done % 200 < batch_size or done == len(texts)):
            print(f"  {done}/{len(texts)} chunks embedded")
    return vectors


def embed_one(text: str) -> list[float]:
    return embed([text], quiet=True)[0]