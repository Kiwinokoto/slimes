FROM python:3.11-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir   uvicorn fastapi pydantic-settings numpy pyarrow pandas aiosqlite

COPY backend/pyproject.toml /app/pyproject.toml
COPY backend/src /app/src
RUN pip install --no-cache-dir -e /app

EXPOSE 8000
CMD ["python", "-m", "bibits_backend.api.main"]
