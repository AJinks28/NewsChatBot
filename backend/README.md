
# Backend — Evently RAG Prototype

## Overview
This backend provides endpoints to create sessions, chat using RAG retrieval from Qdrant, and manage session history stored in Redis.

## Run locally (python)
1. Install requirements: `pip install -r requirements.txt`
2. Ensure Qdrant is running (default: http://localhost:6333) and Redis (redis://localhost:6379)
3. Ingest sample articles: `python backend/ingest.py`
4. Run server: `uvicorn backend.app:app --reload --port 8000`

## Docker (recommended)
Use `docker compose up --build`, then `docker compose exec backend python ingest.py`
