
import os, json, glob
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.http import models as rest

QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
COLLECTION = "news_passages"
EMBED_MODEL = "all-MiniLM-L6-v2"

def split_into_passages(text, max_chars=800):
    # naive splitter by paragraphs/sentences
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    passages = []
    for p in paras:
        if len(p) <= max_chars:
            passages.append(p)
        else:
            # chunk large paragraph
            for i in range(0, len(p), max_chars):
                passages.append(p[i:i+max_chars])
    return passages

def ingest():
    qdrant = QdrantClient(url=QDRANT_URL)
    try:
        qdrant.get_collection(collection_name=COLLECTION)
    except Exception:
        qdrant.recreate_collection(
            collection_name=COLLECTION,
            vectors_config=rest.VectorParams(size=384, distance=rest.Distance.COSINE),
        )
    model = SentenceTransformer(EMBED_MODEL)
    files = glob.glob("sample_articles/*.txt")
    for f in files:
        with open(f, "r") as fh:
            text = fh.read()
        title = os.path.basename(f).replace(".txt","").replace("_"," ")
        passages = split_into_passages(text)
        vectors = model.encode(passages).tolist()
        points = []
        for i, p in enumerate(passages):
            pid = f"{title}_{i}"
            payload = {"title": title, "url": "local", "text": p}
            points.append(rest.PointStruct(id=pid, vector=vectors[i], payload=payload))
        qdrant.upsert(collection_name=COLLECTION, points=points)
    print("Ingest complete. Articles indexed:", len(files))

if __name__ == "__main__":
    ingest()
