"""Enriquecimiento local de cada fragmento: keywords, resumen y entidades.

Todo se hace en local, sin llamar a ningún LLM externo:
  - keywords  -> YAKE
  - resumen   -> extractivo por frecuencia de términos
  - entidades -> spaCy si está instalado; si no, heurística por mayúsculas
"""
import re
from functools import lru_cache

from .config import get_settings


# --------------------------------------------------------------------------- #
#  Keywords (YAKE)
# --------------------------------------------------------------------------- #
@lru_cache
def _yake_extractor():
    import yake

    return yake.KeywordExtractor(lan="es", n=2, top=8, dedupLim=0.9)


def extract_keywords(text: str) -> list[str]:
    try:
        keywords = _yake_extractor().extract_keywords(text)
        # YAKE: menor score = más relevante.
        ordered = [kw for kw, _ in sorted(keywords, key=lambda x: x[1])]
        return ordered[:8]
    except Exception:
        return []


# --------------------------------------------------------------------------- #
#  Resumen extractivo
# --------------------------------------------------------------------------- #
def summarize(text: str, max_sentences: int = 2) -> str:
    sentences = [s.strip() for s in re.split(r"(?<=[\.\?\!])\s+", text.strip()) if s.strip()]
    if len(sentences) <= max_sentences:
        return text.strip()

    words = re.findall(r"\w+", text.lower())
    freq: dict[str, int] = {}
    for w in words:
        if len(w) > 3:
            freq[w] = freq.get(w, 0) + 1

    def score(sentence: str) -> float:
        tokens = re.findall(r"\w+", sentence.lower())
        return sum(freq.get(t, 0) for t in tokens) / (len(tokens) or 1)

    top = set(sorted(sentences, key=score, reverse=True)[:max_sentences])
    # Conservar el orden original de las frases elegidas.
    chosen = [s for s in sentences if s in top][:max_sentences]
    return " ".join(chosen)


# --------------------------------------------------------------------------- #
#  Entidades (spaCy opcional + fallback heurístico)
# --------------------------------------------------------------------------- #
_spacy_nlp = None
_spacy_tried = False


def _get_spacy():
    global _spacy_nlp, _spacy_tried
    if _spacy_tried:
        return _spacy_nlp
    _spacy_tried = True
    try:
        import spacy

        for model in ("es_core_news_sm", "xx_ent_wiki_sm"):
            try:
                _spacy_nlp = spacy.load(model)
                break
            except Exception:
                continue
    except Exception:
        _spacy_nlp = None
    return _spacy_nlp


def extract_entities(text: str) -> list[str]:
    nlp = _get_spacy()
    if nlp is not None:
        try:
            doc = nlp(text[:5000])
            ents = list(
                dict.fromkeys(
                    e.text.strip() for e in doc.ents if len(e.text.strip()) > 2
                )
            )
            return ents[:12]
        except Exception:
            pass

    # Fallback: secuencias de palabras capitalizadas (nombres propios aproximados).
    pattern = r"\b([A-ZÁÉÍÓÚÑ][\wáéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][\wáéíóúñ]+)*)\b"
    seen: list[str] = []
    for cand in re.findall(pattern, text):
        if len(cand) > 2 and cand not in seen:
            seen.append(cand)
    return seen[:12]


# --------------------------------------------------------------------------- #
#  Orquestador
# --------------------------------------------------------------------------- #
def enrich(text: str) -> dict:
    settings = get_settings()
    result: dict = {}
    if settings.enable_keywords:
        result["keywords"] = extract_keywords(text)
    if settings.enable_summary:
        result["summary"] = summarize(text)
    if settings.enable_entities:
        result["entities"] = extract_entities(text)
    return result
