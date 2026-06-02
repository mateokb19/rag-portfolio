"""Configuración centralizada del backend (leída desde variables de entorno / .env)."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # --- Proveedores LLM ---
    # openai | gemini | ollama | kimi | custom
    default_provider: str = "openai"

    # OpenAI
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # Google Gemini
    gemini_api_key: str = ""
    gemini_model: str = "gemini-1.5-flash"

    # Ollama (modelos locales, API compatible con OpenAI). Se autodetecta si está corriendo.
    ollama_base_url: str = "http://localhost:11434/v1"
    ollama_model: str = ""  # vacío => usa el primero detectado
    enable_ollama: bool = True  # autodetección activada

    # Kimi / Moonshot AI (compatible con OpenAI)
    moonshot_api_key: str = ""
    moonshot_base_url: str = "https://api.moonshot.ai/v1"
    moonshot_model: str = "moonshot-v1-8k"

    # Proveedor genérico compatible con OpenAI (DeepSeek, Groq, OpenRouter, LM Studio, vLLM...)
    custom_provider_label: str = "Personalizado"
    custom_api_key: str = ""
    custom_base_url: str = ""
    custom_model: str = ""

    # --- Embeddings locales ---
    # Modelo multilingüe (rinde bien en español). Alternativa: all-MiniLM-L6-v2
    embedding_model: str = "intfloat/multilingual-e5-small"

    # --- Vector store (ChromaDB persistente) ---
    chroma_dir: str = "./data/chroma"
    collection_name: str = "rag_documents"

    # --- Chunking / retrieval ---
    chunk_size: int = 800
    chunk_overlap: int = 120
    top_k: int = 4

    # --- Enriquecimiento local ---
    enable_keywords: bool = True
    enable_summary: bool = True
    enable_entities: bool = True

    # --- CORS ---
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
