"""Selección y descubrimiento de proveedores LLM en tiempo de ejecución.

Soporta:
  - OpenAI
  - Google Gemini
  - Ollama (modelos locales, autodetectado)
  - Kimi / Moonshot AI
  - Cualquier servicio compatible con OpenAI (DeepSeek, Groq, OpenRouter, LM Studio, vLLM...)
"""
from functools import lru_cache

import requests

from ..config import get_settings
from .base import LLMProvider
from .gemini_provider import GeminiProvider
from .openai_provider import OpenAIProvider


def detect_ollama_models(base_url: str) -> list[str]:
    """Devuelve los modelos instalados en Ollama si el servicio está corriendo."""
    root = base_url.rstrip("/")
    if root.endswith("/v1"):
        root = root[: -len("/v1")]
    try:
        resp = requests.get(f"{root}/api/tags", timeout=0.6)
        if resp.ok:
            return [m["name"] for m in resp.json().get("models", [])]
    except Exception:
        pass
    return []


def available_providers() -> list[dict]:
    """Proveedores listos para usar (con clave configurada o servicio disponible).

    Cada entrada: {id, label, model, models?}
    """
    settings = get_settings()
    providers: list[dict] = []

    if settings.openai_api_key:
        providers.append(
            {"id": "openai", "label": "OpenAI", "model": settings.openai_model}
        )

    if settings.gemini_api_key:
        providers.append(
            {"id": "gemini", "label": "Gemini", "model": settings.gemini_model}
        )

    if settings.enable_ollama:
        models = detect_ollama_models(settings.ollama_base_url)
        if models:
            default_model = (
                settings.ollama_model
                if settings.ollama_model in models
                else models[0]
            )
            providers.append(
                {
                    "id": "ollama",
                    "label": "Ollama (local)",
                    "model": default_model,
                    "models": models,
                }
            )

    if settings.moonshot_api_key:
        providers.append(
            {"id": "kimi", "label": "Kimi (Moonshot)", "model": settings.moonshot_model}
        )

    if settings.custom_api_key and settings.custom_base_url:
        providers.append(
            {
                "id": "custom",
                "label": settings.custom_provider_label,
                "model": settings.custom_model,
            }
        )

    return providers


@lru_cache
def _openai() -> OpenAIProvider:
    s = get_settings()
    return OpenAIProvider(s.openai_api_key, s.openai_model, name="openai")


@lru_cache
def _gemini() -> GeminiProvider:
    s = get_settings()
    return GeminiProvider(s.gemini_api_key, s.gemini_model)


@lru_cache
def _kimi() -> OpenAIProvider:
    s = get_settings()
    return OpenAIProvider(
        s.moonshot_api_key, s.moonshot_model, base_url=s.moonshot_base_url, name="kimi"
    )


@lru_cache
def _custom() -> OpenAIProvider:
    s = get_settings()
    return OpenAIProvider(
        s.custom_api_key, s.custom_model, base_url=s.custom_base_url, name="custom"
    )


def _ollama(model: str | None = None) -> OpenAIProvider:
    s = get_settings()
    if not model:
        detected = detect_ollama_models(s.ollama_base_url)
        model = s.ollama_model if s.ollama_model in detected else (detected[0] if detected else "llama3.1")
    return OpenAIProvider(
        "ollama", model, base_url=s.ollama_base_url, name="ollama"
    )


def get_provider(name: str | None = None) -> LLMProvider:
    settings = get_settings()
    name = (name or settings.default_provider).lower()

    if name == "openai":
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY no está configurada en el backend.")
        return _openai()

    if name == "gemini":
        if not settings.gemini_api_key:
            raise ValueError("GEMINI_API_KEY no está configurada en el backend.")
        return _gemini()

    if name == "ollama":
        if not detect_ollama_models(settings.ollama_base_url):
            raise ValueError(
                "Ollama no está disponible. Inícialo (ollama serve) y descarga un modelo "
                "(p. ej. 'ollama pull llama3.1')."
            )
        return _ollama()

    if name == "kimi":
        if not settings.moonshot_api_key:
            raise ValueError("MOONSHOT_API_KEY no está configurada en el backend.")
        return _kimi()

    if name == "custom":
        if not (settings.custom_api_key and settings.custom_base_url):
            raise ValueError(
                "El proveedor personalizado requiere CUSTOM_API_KEY y CUSTOM_BASE_URL."
            )
        return _custom()

    raise ValueError(f"Proveedor desconocido: {name}")
