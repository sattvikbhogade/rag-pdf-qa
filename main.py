import os
import shutil
import inngest
import inngest.fast_api
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from custom_types import IngestRequest, QueryRequest, QueryResponse
from functions import inngest_client, ingest_pdf_fn
from data_loader import query_documents

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

inngest.fast_api.serve(app, inngest_client, [ingest_pdf_fn])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.post("/ingest-pdf")
async def ingest(req: IngestRequest):
    await inngest_client.send(inngest.Event(
        name="app/ingest.pdf",
        data={
            "pdf_path": req.pdf_path,
            "source_id": req.source_id or req.pdf_path,
            "collection": req.collection
        }
    ))
    return {"status": "ingestion started"}


@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    await inngest_client.send(inngest.Event(
        name="app/ingest.pdf",
        data={
            "pdf_path": file_path,
            "source_id": file.filename,
            "collection": "documents"
        }
    ))

    return {"status": "uploaded and ingestion started", "filename": file.filename}


@app.post("/query-pdf-ai", response_model=QueryResponse)
async def query(req: QueryRequest):
    answer, sources, num = query_documents(req.question, req.top_k, req.collection)
    return QueryResponse(answer=answer, sources=sources, num_contexts=num)