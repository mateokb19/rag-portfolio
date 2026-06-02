"""Interfaz común para los proveedores de LLM."""
from abc import ABC, abstractmethod


class LLMProvider(ABC):
    name: str = "base"

    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Devuelve la respuesta del modelo como texto plano."""
        raise NotImplementedError
