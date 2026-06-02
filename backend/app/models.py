"""Esquemas Pydantic de entrada de la API."""
from typing import Optional

from pydantic import BaseModel


class IngestTextRequest(BaseModel):
    text: str
    source: Optional[str] = "texto_pegado"


class IngestUrlRequest(BaseModel):
    url: str


class QueryRequest(BaseModel):
    question: str
    provider: Optional[str] = None
    top_k: Optional[int] = None
