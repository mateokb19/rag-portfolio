"""Prueba de humo del pipeline RAG local (sin llamar a ningún LLM)."""
import os
import shutil
import tempfile

# Usar un directorio temporal aislado para ChromaDB.
TMP = tempfile.mkdtemp(prefix="rag_smoke_")
os.environ["CHROMA_DIR"] = os.path.join(TMP, "chroma")

from app import rag
from app.embeddings import get_embedder
from app.vectorstore import get_store
from app.enrichment import enrich
from app.llm.factory import available_providers

SAMPLE = (
    "La fotosíntesis es el proceso por el cual las plantas convierten la luz solar en energía. "
    "Ocurre en los cloroplastos, que contienen clorofila. "
    "Gracias a este proceso, las plantas producen glucosa y liberan oxígeno a la atmósfera. "
    "El científico Joseph Priestley realizó experimentos clave sobre el oxígeno en Inglaterra. "
    "La fotosíntesis es fundamental para la vida en la Tierra porque sostiene las cadenas alimentarias."
)

print("== Proveedores configurados (sin .env => vacío):", available_providers())

print("\n== Ingestando documento de prueba...")
result = rag.ingest_text(SAMPLE, source="biologia.txt")
print("   ->", result)

print("\n== Enriquecimiento de un fragmento:")
print("   ", enrich(SAMPLE))

print("\n== Documentos indexados:", get_store().list_documents())

print("\n== Recuperación para: '¿Dónde ocurre la fotosíntesis?'")
emb = get_embedder().embed_query("¿Dónde ocurre la fotosíntesis?")
res = get_store().query(emb, top_k=2)
for doc, dist in zip(res["documents"][0], res["distances"][0]):
    print(f"   similitud={1 - dist:.3f}  ->  {doc[:90]}...")

# Limpieza
shutil.rmtree(TMP, ignore_errors=True)
print("\n== OK: pipeline local (embeddings + chunking + enriquecimiento + ChromaDB) funciona.")
