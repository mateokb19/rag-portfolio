# 🔎 RAG Local — Embeddings locales + LLM multi-proveedor

Proyecto full-stack de **Retrieval-Augmented Generation (RAG)** para portafolio.

> Haz preguntas a tus propios documentos (PDF, DOCX, TXT, URL). Los **embeddings y el
> enriquecimiento se calculan 100% en local**; la respuesta la genera el LLM que elijas
> —**OpenAI, Gemini, Kimi, modelos locales con Ollama o cualquier API compatible con OpenAI**—
> citando siempre las fuentes.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-5-646CFF?logo=vite&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-vector%20store-FF6B6B)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ Características

- **Embeddings locales** con `sentence-transformers` (modelo multilingüe E5, ideal para español).
- **Enriquecimiento local** por fragmento: keywords (YAKE), resumen extractivo y entidades (spaCy / heurística).
- **Vector store persistente** con ChromaDB (el índice sobrevive a reinicios).
- **LLM multi-proveedor, conmutable en caliente** desde la interfaz:
  - 🟢 OpenAI · 🔷 Gemini · 🦙 **Ollama (local, autodetectado)** · 🌙 Kimi (Moonshot) · ⚙️ cualquier API compatible con OpenAI (DeepSeek, Groq, OpenRouter, LM Studio, vLLM…).
- **Ingesta flexible**: subir archivos, pegar texto o indexar una URL.
- **Respuestas con Markdown** renderizado y **fuentes citadas** con su % de similitud, keywords y entidades.
- **Anti-alucinación**: si el contexto no contiene la respuesta, el modelo lo dice.

---

## 🏗️ Arquitectura

```
                ┌───────────────────────────────────────────────┐
   React/Vite   │  FastAPI (Python)                             │
   (chat + UI)  │                                               │
      │         │   Ingesta ──► Chunking ──► Enriquecimiento    │   (todo local)
      │  /api   │      │             │            │ keywords      │
      └────────►│   parsers      sentence-      resumen          │
                │  PDF/DOCX/     transformers    entidades        │
                │  TXT/URL           │            │               │
                │                    ▼            ▼               │
                │              ChromaDB (vector store local)      │
                │                    │                            │
                │   Pregunta ──► retrieval (top-k) ──► prompt     │
                │                                       │         │
                │   OpenAI / Gemini / Ollama / Kimi ◄───┘         │
                └───────────────────────────────────────────────┘
```

| Componente      | Tecnología                                                       |
|-----------------|------------------------------------------------------------------|
| Embeddings      | `sentence-transformers` (`intfloat/multilingual-e5-small`)       |
| Vector store    | `ChromaDB` (persistente en disco)                                |
| Enriquecimiento | YAKE (keywords) · resumen extractivo · spaCy/heurística (entidades) |
| Parsers         | `pypdf`, `python-docx`, `BeautifulSoup`                          |
| API             | `FastAPI` + `uvicorn`                                             |
| LLM             | OpenAI · Gemini · Ollama · Kimi/Moonshot · genérico OpenAI-compatible |
| Frontend        | React 18 + Vite + `react-markdown`                               |

---

## 🚀 Puesta en marcha (local / desarrollo)

### 1. Backend

> ⚠️ **Versión de Python:** usa **Python 3.11 o 3.12**. `torch` (dependencia de
> `sentence-transformers`) aún no publica wheels para Python 3.14. Si solo tienes 3.14,
> usa la vía **Docker** (más abajo), que ya corre sobre 3.11.

```powershell
cd rag-portfolio\backend

# entorno virtual (usa 3.11/3.12; ej: py -3.11 -m venv .venv)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# dependencias
pip install -r requirements.txt

# configuración: copia el ejemplo y añade tus claves
copy .env.example .env
notepad .env

# levantar la API
uvicorn app.main:app --reload --port 8000
```

> La primera vez, `sentence-transformers` descarga el modelo de embeddings (~120 MB).
> El índice se guarda en `backend/data/chroma` y **persiste entre reinicios**.

### 2. Frontend

```powershell
cd rag-portfolio\frontend
npm install
npm run dev
```

Abre **http://localhost:5173**.

---

## 🐳 Puesta en marcha con Docker

```powershell
cd rag-portfolio
copy backend\.env.example backend\.env   # añade tus claves
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend:  http://localhost:8000/api/health

---

## 🔑 Configuración (`backend/.env`)

| Variable                       | Descripción                                   | Por defecto                     |
|--------------------------------|-----------------------------------------------|---------------------------------|
| `DEFAULT_PROVIDER`             | `openai` · `gemini` · `ollama` · `kimi` · `custom` | `openai`                  |
| `OPENAI_API_KEY` / `OPENAI_MODEL`   | OpenAI                                    | *(vacío)* / `gpt-4o-mini`       |
| `GEMINI_API_KEY` / `GEMINI_MODEL`   | Google Gemini                            | *(vacío)* / `gemini-1.5-flash`  |
| `MOONSHOT_API_KEY` / `MOONSHOT_MODEL` | Kimi (Moonshot AI)                     | *(vacío)* / `moonshot-v1-8k`    |
| `ENABLE_OLLAMA` / `OLLAMA_MODEL`    | Modelos locales con Ollama (autodetectado) | `true` / *(primero detectado)* |
| `CUSTOM_API_KEY` / `CUSTOM_BASE_URL` / `CUSTOM_MODEL` | Cualquier API compatible con OpenAI | *(vacío)*       |
| `EMBEDDING_MODEL`              | Modelo de embeddings local                    | `intfloat/multilingual-e5-small`|
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | Tamaño y solapamiento de fragmentos          | `800` / `120`                   |
| `TOP_K`                        | Fragmentos recuperados por pregunta           | `4`                             |
| `ENABLE_KEYWORDS` / `ENABLE_SUMMARY` / `ENABLE_ENTITIES` | Enriquecimiento local      | `true`                          |

Solo se muestran en el front los proveedores **disponibles** (con clave configurada o servicio activo).

### 🦙 Usar modelos locales con Ollama

```powershell
# 1. Instala Ollama: https://ollama.com  (queda corriendo como servicio)
# 2. Descarga un modelo:
ollama pull llama3.1      # o qwen2.5, mistral, phi3, gemma2...
```

El backend **autodetecta** Ollama; al refrescar el front aparece el botón **🦙 Ollama (local)**
y todo el pipeline corre sin salir de tu máquina.

### ⚙️ Usar otro proveedor compatible con OpenAI (ej. DeepSeek)

```env
DEFAULT_PROVIDER=custom
CUSTOM_PROVIDER_LABEL=DeepSeek
CUSTOM_API_KEY=sk-...
CUSTOM_BASE_URL=https://api.deepseek.com
CUSTOM_MODEL=deepseek-chat
```

### (Opcional) Mejor reconocimiento de entidades

```powershell
pip install spacy
python -m spacy download es_core_news_sm
```

Sin spaCy, el backend usa un fallback heurístico automáticamente.

---

## 📡 Endpoints de la API

| Método | Ruta                  | Descripción                         |
|--------|-----------------------|-------------------------------------|
| GET    | `/api/health`         | Healthcheck                         |
| GET    | `/api/config`         | Proveedores disponibles + estado    |
| POST   | `/api/ingest/text`    | Indexar texto pegado                |
| POST   | `/api/ingest/file`    | Indexar archivo (PDF/DOCX/TXT/MD)   |
| POST   | `/api/ingest/url`     | Indexar contenido de una URL        |
| POST   | `/api/query`          | Preguntar (con `provider` opcional) |
| GET    | `/api/documents`      | Listar documentos indexados         |
| DELETE | `/api/documents/{id}` | Eliminar un documento               |
| DELETE | `/api/documents`      | Vaciar el índice                    |

Docs interactivas (Swagger): **http://localhost:8000/docs**

---

## 🧠 ¿Cómo funciona el RAG?

1. **Ingesta** → se extrae el texto del documento (PDF/DOCX/TXT/URL).
2. **Chunking** → se divide en fragmentos respetando límites de oración, con solapamiento.
3. **Enriquecimiento local** → por cada fragmento se calculan keywords, resumen y entidades.
4. **Embeddings** → cada fragmento se vectoriza localmente y se guarda en ChromaDB.
5. **Pregunta** → la consulta se vectoriza y se recuperan los `top_k` fragmentos más similares.
6. **Generación** → el contexto + la pregunta se envían al LLM elegido, que responde
   **citando las fuentes** `[n]` y rechazando lo que no esté en el contexto.

---

## 📁 Estructura

```
rag-portfolio/
├── backend/                 # FastAPI + embeddings locales + ChromaDB
│   ├── app/
│   │   ├── main.py          # endpoints REST
│   │   ├── rag.py           # ingesta + retrieval + prompt
│   │   ├── embeddings.py    # sentence-transformers (E5 multilingüe)
│   │   ├── vectorstore.py   # ChromaDB persistente
│   │   ├── ingestion.py     # parsers + chunking
│   │   ├── enrichment.py    # YAKE + resumen + entidades
│   │   ├── config.py
│   │   └── llm/             # OpenAI · Gemini · Ollama · Kimi · custom (factory)
│   ├── requirements.txt · Dockerfile · .env.example
│   └── smoke_test.py        # prueba del pipeline local (sin LLM)
├── frontend/                # React + Vite (chat + ingesta + fuentes)
│   └── src/{App, api, components/{Sidebar, Chat, Sources}}
├── docker-compose.yml
├── README.md · LICENSE · .gitignore
```

---

## 📝 Roadmap

- [ ] Reranking con cross-encoder.
- [ ] Streaming de la respuesta (SSE).
- [ ] Historial de conversación / memoria.
- [ ] Selector del modelo concreto dentro de Ollama.
- [ ] Autenticación y multi-usuario.
- [ ] Evaluación de calidad (RAGAS).

---

## 📄 Licencia

MIT © mateokb19
