import os
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from dotenv import load_dotenv

load_dotenv()

client = QdrantClient(url=os.getenv("QDRANT_URL"))

EMBED_DIM = 768  # Gemini text-embedding-004 output size

def ensure_collection(collection_name: str):
    existing = [c.name for c in client.get_collections().collections]
    if collection_name not in existing:
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=EMBED_DIM, distance=Distance.COSINE)
        )

def upsert_chunks(collection_name: str, points: list):
    client.upsert(collection_name=collection_name, points=points)

def search(collection_name: str, query_vector: list, top_k: int):
    return client.query_points(
        collection_name=collection_name,
        query=query_vector,
        limit=top_k
    ).points