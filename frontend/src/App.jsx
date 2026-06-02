import { useCallback, useEffect, useState } from 'react'
import Sidebar from './components/Sidebar.jsx'
import Chat from './components/Chat.jsx'
import { getConfig, listDocuments } from './api.js'

export default function App() {
  const [config, setConfig] = useState(null)
  const [provider, setProvider] = useState('')
  const [documents, setDocuments] = useState([])
  const [error, setError] = useState('')

  const refresh = useCallback(async () => {
    try {
      const [cfg, docs] = await Promise.all([getConfig(), listDocuments()])
      setConfig(cfg)
      setDocuments(docs)
      setProvider((prev) => {
        const ids = cfg.providers.map((p) => p.id)
        if (prev && ids.includes(prev)) return prev
        if (ids.includes(cfg.default_provider)) return cfg.default_provider
        return ids[0] || ''
      })
      setError('')
    } catch {
      setError('No se pudo conectar con el backend. ¿Está corriendo en http://localhost:8000?')
    }
  }, [])

  useEffect(() => {
    refresh()
  }, [refresh])

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <span className="logo">◆</span>
          <div>
            <h1>RAG Local</h1>
            <p>embeddings locales + enriquecimiento + LLM</p>
          </div>
        </div>
        {config && (
          <div className="meta">
            <span className="pill">🧠 {config.embedding_model}</span>
            <span className="pill">📚 {config.indexed_chunks} fragmentos</span>
          </div>
        )}
      </header>

      {error && <div className="error-banner">{error}</div>}

      <div className="layout">
        <Sidebar
          config={config}
          provider={provider}
          setProvider={setProvider}
          documents={documents}
          onChange={refresh}
        />
        <Chat config={config} provider={provider} ready={documents.length > 0} />
      </div>
    </div>
  )
}
