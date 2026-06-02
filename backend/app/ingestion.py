"""Parsers de documentos (PDF, DOCX, TXT/MD, URL) y troceado (chunking)."""
import io
import re

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
import docx


# --------------------------------------------------------------------------- #
#  Parsers
# --------------------------------------------------------------------------- #
def parse_pdf(data: bytes) -> str:
    reader = PdfReader(io.BytesIO(data))
    return "\n\n".join((page.extract_text() or "") for page in reader.pages)


def parse_docx(data: bytes) -> str:
    document = docx.Document(io.BytesIO(data))
    return "\n".join(p.text for p in document.paragraphs)


def parse_txt(data: bytes) -> str:
    return data.decode("utf-8", errors="ignore")


def parse_file(filename: str, data: bytes) -> str:
    name = (filename or "").lower()
    if name.endswith(".pdf"):
        return parse_pdf(data)
    if name.endswith(".docx"):
        return parse_docx(data)
    if name.endswith((".txt", ".md", ".markdown")):
        return parse_txt(data)
    raise ValueError(
        f"Formato no soportado: {filename}. Usa PDF, DOCX, TXT o MD."
    )


def parse_url(url: str) -> str:
    resp = requests.get(
        url, timeout=20, headers={"User-Agent": "Mozilla/5.0 (RAG-Portfolio)"}
    )
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]):
        tag.decompose()
    text = soup.get_text("\n")
    return re.sub(r"\n{3,}", "\n\n", text).strip()


# --------------------------------------------------------------------------- #
#  Chunking
# --------------------------------------------------------------------------- #
def split_sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[\.\?\!])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Trocea respetando límites de oración, con solapamiento entre fragmentos."""
    sentences = split_sentences(text)
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for sentence in sentences:
        s_len = len(sentence)

        # Oración más larga que un chunk: la partimos por caracteres.
        if s_len > chunk_size:
            if current:
                chunks.append(" ".join(current))
                current, current_len = [], 0
            step = max(1, chunk_size - overlap)
            for i in range(0, s_len, step):
                chunks.append(sentence[i : i + chunk_size])
            continue

        if current_len + s_len + 1 > chunk_size and current:
            chunks.append(" ".join(current))
            # Mantener oraciones finales como solapamiento.
            keep: list[str] = []
            keep_len = 0
            for sent in reversed(current):
                if keep_len + len(sent) > overlap:
                    break
                keep.insert(0, sent)
                keep_len += len(sent) + 1
            current, current_len = keep, keep_len

        current.append(sentence)
        current_len += s_len + 1

    if current:
        chunks.append(" ".join(current))

    return [c.strip() for c in chunks if c.strip()]
