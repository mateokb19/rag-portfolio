"""Aplicación FastAPI que expone el pipeline RAG."""
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from . import rag
from .config import get_settings
from .ingestion import parse_file, parse_url
from .llm.factory import available_providers
from .models import IngestTextRequest, IngestUrlRequest, QueryRequest
from .vectorstore import get_store

settings = get_settings()

app = FastAPI(title="RAG Local API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/config")
def config():
    return {
        "providers": available_providers(),
        "default_provider": settings.default_provider,
        "embedding_model": settings.embedding_model,
        "enrichment": {
            "keywords": settings.enable_keywords,
            "summary": settings.enable_summary,
            "entities": settings.enable_entities,
        },
        "indexed_chunks": get_store().count(),
    }


@app.post("/api/ingest/text")
def ingest_text(req: IngestTextRequest):
    if not req.text.strip():
        raise HTTPException(400, "El texto está vacío.")
    return rag.ingest_text(req.text, req.source or "texto_pegado")


@app.post("/api/ingest/file")
async def ingest_file(file: UploadFile = File(...)):
    data = await file.read()
    try:
        text = parse_file(file.filename, data)
    except ValueError as e:
        raise HTTPException(400, str(e))
    if not text.strip():
        raise HTTPException(400, "No se pudo extraer texto del archivo.")
    return rag.ingest_text(text, file.filename)


@app.post("/api/ingest/url")
def ingest_url(req: IngestUrlRequest):
    try:
        text = parse_url(req.url)
    except Exception as e:
        raise HTTPException(400, f"No se pudo leer la URL: {e}")
    if not text.strip():
        raise HTTPException(400, "La URL no devolvió texto utilizable.")
    return rag.ingest_text(text, req.url)


@app.post("/api/query")
def query(req: QueryRequest):
    if not req.question.strip():
        raise HTTPException(400, "La pregunta está vacía.")
    try:
        return rag.answer(req.question, req.provider, req.top_k)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/api/documents")
def documents():
    return get_store().list_documents()


@app.delete("/api/documents/{doc_id}")
def delete_document(doc_id: str):
    get_store().delete_document(doc_id)
    return {"status": "deleted", "doc_id": doc_id}


@app.delete("/api/documents")
def reset():
    get_store().reset()
    return {"status": "reset"}
