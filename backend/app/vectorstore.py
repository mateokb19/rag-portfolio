"""Vector store local y persistente basado en ChromaDB."""
import logging
from functools import lru_cache

import chromadb
from chromadb.config import Settings as ChromaSettings

from .config import get_settings

# Silencia los avisos de telemetría de ChromaDB (telemetría ya desactivada).
logging.getLogger("chromadb.telemetry").setLevel(logging.CRITICAL)


class VectorStore:
    def __init__(self, persist_dir: str, collection_name: str):
        self.client = chromadb.PersistentClient(
            path=persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},  # distancia coseno
        )

    def add(self, ids, embeddings, documents, metadatas):
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

    def query(self, embedding, top_k):
        return self.collection.query(
            query_embeddings=[embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

    def count(self) -> int:
        return self.collection.count()

    def list_documents(self) -> list[dict]:
        """Agrupa los fragmentos por documento de origen."""
        data = self.collection.get(include=["metadatas"])
        docs: dict[str, dict] = {}
        for meta in data.get("metadatas", []):
            doc_id = meta.get("doc_id")
            if doc_id not in docs:
                docs[doc_id] = {
                    "doc_id": doc_id,
                    "source": meta.get("source"),
                    "created_at": meta.get("created_at"),
                    "chunks": 0,
                }
            docs[doc_id]["chunks"] += 1
        return sorted(
            docs.values(), key=lambda d: d.get("created_at") or "", reverse=True
        )

    def delete_document(self, doc_id: str):
        self.collection.delete(where={"doc_id": doc_id})

    def reset(self):
        name = self.collection.name
        self.client.delete_collection(name)
        self.collection = self.client.get_or_create_collection(
            name=name, metadata={"hnsw:space": "cosine"}
        )


@lru_cache
def get_store() -> VectorStore:
    settings = get_settings()
    return VectorStore(settings.chroma_dir, settings.collection_name)
