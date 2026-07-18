# Build context is the project root (set in docker-compose.yml)
FROM python:3.11-slim

WORKDIR /app

# Install dependencies first for layer caching
COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source files into /app
COPY backend/ ./

# Copy frontend static assets into /app/frontend (served by FastAPI)
COPY frontend/ ./frontend/

# SQLite data directory will be mounted as a volume
RUN mkdir -p /app/data

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
