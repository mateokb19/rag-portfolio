import { useState } from 'react'
import {
  ingestText,
  ingestUrl,
  ingestFile,
  deleteDocument,
  resetDocuments,
} from '../api.js'

const TABS = [
  { id: 'file', label: '📄 Archivo' },
  { id: 'text', label: '✍️ Texto' },
  { id: 'url', label: '🔗 URL' },
]

const PROVIDER_ICON = {
  openai: '🟢',
  gemini: '🔷',
  ollama: '🦙',
  kimi: '🌙',
  custom: '⚙️',
}

export default function Sidebar({ config, provider, setProvider, documents, onChange }) {
  const [tab, setTab] = useState('file')
  const [text, setText] = useState('')
  const [url, setUrl] = useState('')
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState(null)

  const run = async (fn) => {
    setBusy(true)
    setMsg(null)
    try {
      const r = await fn()
      setMsg({ ok: true, text: `Indexado: ${r.chunks} fragmento(s)` })
      setText('')
      setUrl('')
      await onChange()
    } catch (e) {
      setMsg({ ok: false, text: e.message })
    } finally {
      setBusy(false)
    }
  }

  const onFile = (e) => {
    const file = e.target.files?.[0]
    if (file) run(() => ingestFile(file))
    e.target.value = ''
  }

  return (
    <aside className="sidebar">
      <section className="panel">
        <h2>Proveedor LLM</h2>
        {config?.providers?.length ? (
          <div className="provider-group">
            {config.providers.map((p) => (
              <button
                key={p.id}
                className={`provider-btn ${provider === p.id ? 'active' : ''}`}
                onClick={() => setProvider(p.id)}
                title={p.model}
              >
                <span>{PROVIDER_ICON[p.id] || '🤖'} {p.label}</span>
                <small>{p.model}</small>
              </button>
            ))}
          </div>
        ) : (
          <p className="hint warn">
            Ningún proveedor disponible. Añade una API key (OpenAI, Gemini, Kimi…) en el
            .env del backend, o inicia Ollama para modelos locales.
          </p>
        )}
      </section>

      <section className="panel">
        <h2>Agregar conocimiento</h2>
        <div className="tabs">
          {TABS.map((t) => (
            <button
              key={t.id}
              className={`tab ${tab === t.id ? 'active' : ''}`}
              onClick={() => setTab(t.id)}
            >
              {t.label}
            </button>
          ))}
        </div>

        {tab === 'file' && (
          <label className={`dropzone ${busy ? 'disabled' : ''}`}>
            <input
              type="file"
              accept=".pdf,.docx,.txt,.md,.markdown"
              onChange={onFile}
              disabled={busy}
              hidden
            />
            <span>📤 Click para subir</span>
            <small>PDF · DOCX · TXT · MD</small>
          </label>
        )}

        {tab === 'text' && (
          <div className="stack">
            <textarea
              placeholder="Pega aquí el texto que quieres indexar…"
              value={text}
              onChange={(e) => setText(e.target.value)}
              rows={6}
            />
            <button
              className="primary"
              disabled={busy || !text.trim()}
              onClick={() => run(() => ingestText(text, 'texto_pegado'))}
            >
              Indexar texto
            </button>
          </div>
        )}

        {tab === 'url' && (
          <div className="stack">
            <input
              type="url"
              placeholder="https://ejemplo.com/articulo"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
            />
            <button
              className="primary"
              disabled={busy || !url.trim()}
              onClick={() => run(() => ingestUrl(url))}
            >
              Indexar URL
            </button>
          </div>
        )}

        {busy && <p className="hint">⏳ Procesando (embeddings + enriquecimiento)…</p>}
        {msg && (
          <p className={`hint ${msg.ok ? 'ok' : 'warn'}`}>
            {msg.ok ? '✓ ' : '✗ '}
            {msg.text}
          </p>
        )}
      </section>

      <section className="panel docs">
        <div className="docs-head">
          <h2>Documentos ({documents.length})</h2>
          {documents.length > 0 && (
            <button
              className="link danger"
              onClick={() => run(() => resetDocuments())}
            >
              Borrar todo
            </button>
          )}
        </div>
        {documents.length === 0 ? (
          <p className="hint">Aún no hay documentos indexados.</p>
        ) : (
          <ul className="doc-list">
            {documents.map((d) => (
              <li key={d.doc_id}>
                <div className="doc-info">
                  <span className="doc-name" title={d.source}>
                    {d.source}
                  </span>
                  <span className="doc-meta">{d.chunks} fragmentos</span>
                </div>
                <button
                  className="link danger"
                  title="Eliminar"
                  onClick={() => run(() => deleteDocument(d.doc_id))}
                >
                  ✕
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>
    </aside>
  )
}
