"""Lógica RAG: ingesta (chunk + enriquecer + embeber + guardar) y consulta."""
import uuid
from datetime import datetime, timezone

from .config import get_settings
from .embeddings import get_embedder
from .enrichment import enrich
from .ingestion import chunk_text
from .llm.factory import get_provider
from .vectorstore import get_store


SYSTEM_PROMPT = (
    "Eres un asistente de preguntas y respuestas. Respondes EXCLUSIVAMENTE con base "
    "en el CONTEXTO recuperado de los documentos del usuario. Reglas:\n"
    "1. Si la respuesta no está en el contexto, dilo claramente; no inventes.\n"
    "2. Cita las fuentes relevantes usando los marcadores [n] que aparecen en el contexto.\n"
    "3. Sé conciso y preciso.\n"
    "4. Responde SIEMPRE en el mismo idioma de la pregunta."
)


def ingest_text(
    text: str, source: str, doc_id: str | None = None, extra_meta: dict | None = None
) -> dict:
    settings = get_settings()
    embedder = get_embedder()
    store = get_store()

    doc_id = doc_id or str(uuid.uuid4())
    chunks = chunk_text(text, settings.chunk_size, settings.chunk_overlap)
    if not chunks:
        return {"doc_id": doc_id, "source": source, "chunks": 0}

    embeddings = embedder.embed_documents(chunks)
    created = datetime.now(timezone.utc).isoformat()

    ids, documents, metadatas = [], [], []
    for i, chunk in enumerate(chunks):
        meta = {
            "doc_id": doc_id,
            "source": source,
            "chunk_index": i,
            "created_at": created,
        }
        enrichment = enrich(chunk)
        if "keywords" in enrichment:
            meta["keywords"] = ", ".join(enrichment["keywords"])
        if "summary" in enrichment:
            meta["summary"] = enrichment["summary"]
        if "entities" in enrichment:
            meta["entities"] = ", ".join(enrichment["entities"])
        if extra_meta:
            meta.update(extra_meta)

        ids.append(f"{doc_id}:{i}")
        documents.append(chunk)
        metadatas.append(meta)

    store.add(ids, embeddings, documents, metadatas)
    return {"doc_id": doc_id, "source": source, "chunks": len(chunks)}


def answer(
    question: str, provider: str | None = None, top_k: int | None = None
) -> dict:
    settings = get_settings()
    top_k = top_k or settings.top_k
    store = get_store()

    if store.count() == 0:
        return {
            "answer": "Aún no hay documentos indexados. Sube un archivo, pega texto o indexa una URL primero.",
            "sources": [],
            "provider": provider or settings.default_provider,
        }

    q_emb = get_embedder().embed_query(question)
    res = store.query(q_emb, top_k)

    docs = res["documents"][0]
    metas = res["metadatas"][0]
    dists = res["distances"][0]

    context_blocks, sources = [], []
    for i, (doc, meta, dist) in enumerate(zip(docs, metas, dists), start=1):
        context_blocks.append(f"[{i}] (fuente: {meta.get('source', '?')})\n{doc}")
        sources.append(
            {
                "index": i,
                "source": meta.get("source"),
                "doc_id": meta.get("doc_id"),
                "chunk_index": meta.get("chunk_index"),
                "score": round(1 - dist, 4),  # distancia coseno -> similitud
                "snippet": doc[:300] + ("..." if len(doc) > 300 else ""),
                "keywords": meta.get("keywords", ""),
                "summary": meta.get("summary", ""),
                "entities": meta.get("entities", ""),
            }
        )

    context = "\n\n".join(context_blocks)
    user_prompt = (
        f"CONTEXTO:\n{context}\n\n"
        f"PREGUNTA: {question}\n\n"
        "Responde citando las fuentes relevantes con [n]."
    )

    llm = get_provider(provider)
    text = llm.generate(SYSTEM_PROMPT, user_prompt)
    return {"answer": text, "sources": sources, "provider": llm.name}
