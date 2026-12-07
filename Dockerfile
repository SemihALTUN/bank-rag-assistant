# API image: FastAPI + retrieval pipeline. Ollama stays on the host (it needs the GPU).
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/models

WORKDIR /app

# CPU-only PyTorch keeps the image ~2 GB smaller than the default CUDA build.
COPY requirements.txt .
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
 && grep -v -E "^(torch|nvidia-|triton)" requirements.txt > requirements-docker.txt \
 && pip install --no-cache-dir -r requirements-docker.txt

COPY src ./src
COPY scripts ./scripts
COPY data ./data

EXPOSE 8000
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
