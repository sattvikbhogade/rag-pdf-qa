from pydantic import BaseModel
from typing import Optional, List

class IngestRequest(BaseModel):
    pdf_path: str
    source_id: Optional[str] = None
    collection: str = "documents"

class QueryRequest(BaseModel):
    question: str
    top_k: int = 5
    collection: str = "documents"

class QueryResponse(BaseModel):
    answer: str
    sources: List[str]
    num_contexts: int