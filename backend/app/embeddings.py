"""Embeddings locales con sentence-transformers (sin llamadas a APIs externas)."""
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from .config import get_settings


class Embedder:
    """Genera vectores localmente. Maneja el prefijo requerido por los modelos E5."""

    def __init__(self, model_name: str):
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        # Los modelos de la familia E5 esperan prefijos "query:" / "passage:".
        self.is_e5 = "e5" in model_name.lower()

    def _prefix(self, texts: list[str], kind: str) -> list[str]:
        if not self.is_e5:
            return texts
        prefix = "query: " if kind == "query" else "passage: "
        return [prefix + t for t in texts]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        inputs = self._prefix(texts, "passage")
        vecs = self.model.encode(
            inputs, normalize_embeddings=True, convert_to_numpy=True
        )
        return vecs.tolist()

    def embed_query(self, text: str) -> list[float]:
        inputs = self._prefix([text], "query")
        vec = self.model.encode(
            inputs, normalize_embeddings=True, convert_to_numpy=True
        )[0]
        return vec.tolist()


@lru_cache
def get_embedder() -> Embedder:
    settings = get_settings()
    return Embedder(settings.embedding_model)
