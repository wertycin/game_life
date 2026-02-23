FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    GAME_LIFE_COMPUTE=auto

RUN pip install --no-cache-dir uv

# Install runtime deps (kept minimal on purpose)
RUN uv pip install --system --no-cache-dir "fastapi>=0.110" "uvicorn>=0.23" torch

COPY src /app/src

EXPOSE 8000

CMD ["uvicorn", "src.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
