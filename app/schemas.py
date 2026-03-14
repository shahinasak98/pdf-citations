from pydantic import BaseModel, Field
from typing import List, Optional


class IndexResponse(BaseModel):
    document_id: str
    filename: str
    chunks_indexed: int


class Citation(BaseModel):
    filename: str
    page: int
    chunk_id: str
    snippet: str


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1)
    document_id: Optional[str] = None  # if None => search across all indexed docs


class AskResponse(BaseModel):
    answer: str
    citations: List[Citation]