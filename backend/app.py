
import os
import uuid
import time
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from qdrant_client import QdrantClient
from qdrant_client.http import models as rest
from sentence_transformers import SentenceTransformer
import redis
import json

QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
COLLECTION = "news_passages"

# Initialize clients
qdrant = QdrantClient(url=QDRANT_URL)
redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)
embedder = SentenceTransformer("all-MiniLM-L6-v2")

app = FastAPI(title="Evently RAG Chatbot - Minimal Prototype")

# Pydantic models
class SessionCreateResp(BaseModel):
    session_id: str

class ChatReq(BaseModel):
    session_id: str
    message: str
    top_k: Optional[int] = 5

class ChatResp(BaseModel):
    reply: str
    sources: List[dict]

# Utility functions
def ensure_collection():
    try:
        info = qdrant.get_collection(collection_name=COLLECTION)
    except Exception:
        qdrant.recreate_collection(
            collection_name=COLLECTION,
            vectors_config=rest.VectorParams(size=384, distance=rest.Distance.COSINE),
        )

def append_history(session_id, role, text):
    key = f"session:{session_id}:history"
    item = json.dumps({"role": role, "text": text, "ts": int(time.time())})
    redis_client.rpush(key, item)
    # cap history length
    redis_client.ltrim(key, -200, -1)

def get_history(session_id):
    key = f"session:{session_id}:history"
    items = redis_client.lrange(key, 0, -1)
    return [json.loads(x) for x in items]

def generate_answer(query, contexts):
    # Placeholder generation - concatenate contexts and answer.
    if not contexts:
        return "I couldn't find relevant information in the news corpus."
    combined = "\n\n".join([f"Source: {c['title']}\n{c['text']}" for c in contexts])
    answer = f"Based on the retrieved news passages:\n\n{combined}\n\nAnswer: {query} -> Refer to the sources above."
    return answer

@app.post("/api/session", response_model=SessionCreateResp)
def create_session():
    s = str(uuid.uuid4())
    append_history(s, "system", "Session created")
    return {"session_id": s}

@app.post("/api/chat", response_model=ChatResp)
def chat(req: ChatReq):
    ensure_collection()
    # store user message
    append_history(req.session_id, "user", req.message)
    # embed query
    emb = embedder.encode(req.message).tolist()
    # search qdrant
    try:
        hits = qdrant.search(collection_name=COLLECTION, query_vector=emb, limit=req.top_k)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Vector DB search error: {e}")
    contexts = []
    for h in hits:
        payload = h.payload
        contexts.append({"title": payload.get("title"), "url": payload.get("url"), "text": payload.get("text")})
    # generate answer (placeholder)
    reply = generate_answer(req.message, contexts)
    append_history(req.session_id, "bot", reply)
    return {"reply": reply, "sources": contexts}

@app.get("/api/session/{session_id}/history")
def history(session_id: str):
    return {"history": get_history(session_id)}

@app.delete("/api/session/{session_id}")
def reset_session(session_id: str):
    key = f"session:{session_id}:history"
    redis_client.delete(key)
    return {"ok": True}
