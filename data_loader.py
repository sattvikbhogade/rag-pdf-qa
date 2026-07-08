import os, uuid
from pypdf import PdfReader
from google import genai
from google.genai import types
from qdrant_client.models import PointStruct
from vector_db import ensure_collection, upsert_chunks, search
from dotenv import load_dotenv

load_dotenv()
gclient = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def extract_text(pdf_path: str) -> str:
    reader = PdfReader(pdf_path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)

def chunk_text(text: str, chunk_size: int = 800, overlap: int = 100) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks

def embed_text(text: str) -> list[float]:
    result = gclient.models.embed_content(
        model="gemini-embedding-001",
        contents=text,
        config=types.EmbedContentConfig(output_dimensionality=768)
    )
    return result.embeddings[0].values

def ingest_pdf(pdf_path: str, source_id: str, collection: str) -> int:
    ensure_collection(collection)
    text = extract_text(pdf_path)
    chunks = chunk_text(text)

    points = []
    for chunk in chunks:
        vector = embed_text(chunk)
        points.append(PointStruct(
            id=str(uuid.uuid4()),
            vector=vector,
            payload={"text": chunk, "source": source_id}
        ))
    upsert_chunks(collection, points)
    return len(points)

def query_documents(question: str, top_k: int, collection: str):
    q_vector = embed_text(question)
    results = search(collection, q_vector, top_k)
    contexts = [r.payload["text"] for r in results]
    sources = list(set(r.payload["source"] for r in results))

    prompt = f"""Answer the question using ONLY this context. If the answer isn't in the context, say so.

Context:
{chr(10).join(contexts)}

Question: {question}
"""
    response = gclient.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text, sources, len(contexts)