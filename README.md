# Evently — RAG-Powered News Chatbot (Minimal Working Prototype)

This repository is a minimal, **docker-ready** RAG (Retrieval-Augmented Generation) prototype for a news chatbot. It demonstrates:
- Ingesting news articles, splitting into passages and embedding them using `sentence-transformers`.
- Storing embeddings in **Qdrant** vector database.
- Retrieving top-k passages for a query and producing a simple generated response (concatenation/summarization of retrieved passages).
- Session-based chat history using **Redis**.
- REST API built with **FastAPI**.

> This is a working prototype you can run locally via Docker Compose. The LLM generation step is a placeholder (simple context concat). You can plug-in Google Gemini or any LLM by replacing the `generate_answer` function in `app.py`.

## What is included
- `backend/` — FastAPI app, ingest script, sample articles
- `requirements.txt` — Python dependencies
- `Dockerfile` & `docker-compose.yml` — run backend, Qdrant, and Redis locally
- `README.md` — this file

## Quick start (Docker)
Make sure Docker and Docker Compose are installed.

1. Build & start services:
```
docker compose up --build
```

2. Wait until Qdrant & Redis services are healthy. Then ingest sample articles:
```
# exec into backend container (or run locally)
docker compose exec backend python ingest.py
```

3. API (default): `http://localhost:8000`
- Create session: `POST /api/session` → returns `{ "session_id": "<uuid>" }`
- Chat: `POST /api/chat` with JSON `{"session_id": "...", "message": "your question", "top_k": 5}`
- Get history: `GET /api/session/{session_id}/history`
- Reset session: `DELETE /api/session/{session_id}`

## Notes & How to plug Gemini (or other LLM)
The current `generate_answer` function in `backend/app.py` simply concatenates retrieved passages and returns them. To use Google Gemini or OpenAI:
- Replace `generate_answer` to call the relevant API with a prompt including retrieved passages.
- Ensure to add necessary environment variables (API keys) and update Docker image / env if needed.

## Files of interest
- `backend/app.py` — main FastAPI app and endpoints
- `backend/ingest.py` — ingest sample articles, embed, and upsert to Qdrant
- `backend/sample_articles/` — 5 short sample news articles
- `docker-compose.yml`, `Dockerfile` — docker setup

## Environment variables (backend)
- `QDRANT_URL` (default `http://qdrant:6333`) — Qdrant endpoint (container name used by docker-compose)
- `REDIS_URL` (default `redis://redis:6379/0`) — Redis endpoint

## License & Disclaimer
This is a minimal prototype created for assignment/demo purposes. It is intentionally simple and meant to be extended.
