"""Proveedor LLM: Google Gemini."""
import google.generativeai as genai

from .base import LLMProvider


class GeminiProvider(LLMProvider):
    name = "gemini"

    def __init__(self, api_key: str, model: str):
        genai.configure(api_key=api_key)
        self.model_name = model

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        model = genai.GenerativeModel(
            self.model_name, system_instruction=system_prompt
        )
        resp = model.generate_content(
            user_prompt,
            generation_config={"temperature": 0.2},
        )
        return (resp.text or "").strip()
