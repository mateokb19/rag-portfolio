"""Proveedor LLM compatible con OpenAI (OpenAI, Ollama, Kimi, DeepSeek, etc.).

Cualquier servicio con API compatible con OpenAI funciona pasando ``base_url``.
"""
from openai import OpenAI

from .base import LLMProvider


class OpenAIProvider(LLMProvider):
    def __init__(
        self,
        api_key: str,
        model: str,
        base_url: str | None = None,
        name: str = "openai",
    ):
        # Algunos backends locales (Ollama) no requieren clave: usamos un placeholder.
        self.client = OpenAI(api_key=api_key or "not-needed", base_url=base_url)
        self.model = model
        self.name = name

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
        )
        return (resp.choices[0].message.content or "").strip()
