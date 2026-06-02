"""Prueba E2E: sube el PDF por la API e interroga al LLM (Gemini)."""
import sys

from fastapi.testclient import TestClient

from app.main import app

PDF = r"C:\Users\mateo\OneDrive\Escritorio\La_Importancia_del_Sistema_Operativo.pdf"
QUESTIONS = [
    "¿Qué es un sistema operativo y para qué sirve?",
    "Menciona las funciones principales de un sistema operativo según el documento.",
    "¿Cuál es la capital de Francia?",  # fuera de contexto -> debe decir que no está
]

client = TestClient(app)

print("== Config:", client.get("/api/config").json())

print("\n== Subiendo PDF...")
with open(PDF, "rb") as f:
    r = client.post(
        "/api/ingest/file",
        files={"file": ("La_Importancia_del_Sistema_Operativo.pdf", f, "application/pdf")},
    )
if r.status_code != 200:
    print("ERROR ingest:", r.status_code, r.text)
    sys.exit(1)
print("   ->", r.json())

for q in QUESTIONS:
    print("\n" + "=" * 70)
    print("PREGUNTA:", q)
    r = client.post("/api/query", json={"question": q, "provider": "gemini"})
    if r.status_code != 200:
        print("ERROR:", r.status_code, r.text)
        continue
    data = r.json()
    print("PROVEEDOR:", data["provider"])
    print("RESPUESTA:\n", data["answer"])
    print("FUENTES:")
    for s in data["sources"]:
        print(f"   [{s['index']}] {s['source']}  sim={s['score']:.3f}")
