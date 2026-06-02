import { useEffect, useRef, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { query } from '../api.js'
import Sources from './Sources.jsx'

const providerLabel = (config, id) =>
  config?.providers?.find((p) => p.id === id)?.label || id

export default function Chat({ config, provider, ready }) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const endRef = useRef(null)

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, busy])

  const send = async () => {
    const question = input.trim()
    if (!question || busy) return
    setInput('')
    setMessages((m) => [...m, { role: 'user', text: question }])
    setBusy(true)
    try {
      const res = await query(question, provider)
      setMessages((m) => [
        ...m,
        {
          role: 'assistant',
          text: res.answer,
          sources: res.sources,
          provider: res.provider,
        },
      ])
    } catch (e) {
      setMessages((m) => [
        ...m,
        { role: 'assistant', text: `⚠️ Error: ${e.message}`, error: true },
      ])
    } finally {
      setBusy(false)
    }
  }

  const onKey = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      send()
    }
  }

  return (
    <main className="chat">
      <div className="messages">
        {messages.length === 0 && (
          <div className="empty">
            <span className="empty-logo">💬</span>
            <h3>Hazle preguntas a tus documentos</h3>
            <p>
              {ready
                ? 'Escribe una pregunta abajo. Las respuestas se basan únicamente en lo que indexaste.'
                : 'Primero agrega conocimiento desde el panel izquierdo (archivo, texto o URL).'}
            </p>
          </div>
        )}

        {messages.map((m, i) => (
          <div key={i} className={`bubble-row ${m.role}`}>
            <div className={`bubble ${m.role} ${m.error ? 'error' : ''}`}>
              {m.role === 'assistant' && !m.error ? (
                <div className="markdown">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {m.text}
                  </ReactMarkdown>
                </div>
              ) : (
                <p className="bubble-text">{m.text}</p>
              )}
              {m.provider && (
                <span className="provider-tag">
                  vía {providerLabel(config, m.provider)}
                </span>
              )}
              {m.sources?.length > 0 && <Sources sources={m.sources} />}
            </div>
          </div>
        ))}

        {busy && (
          <div className="bubble-row assistant">
            <div className="bubble assistant">
              <span className="typing">
                <i></i>
                <i></i>
                <i></i>
              </span>
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      <div className="composer">
        <textarea
          placeholder={
            config?.providers?.length
              ? 'Escribe tu pregunta… (Enter para enviar, Shift+Enter salto de línea)'
              : 'Configura una API key en el backend para empezar'
          }
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={onKey}
          disabled={busy || !config?.providers?.length}
          rows={1}
        />
        <button
          className="primary send"
          onClick={send}
          disabled={busy || !input.trim() || !config?.providers?.length}
        >
          Enviar
        </button>
      </div>
    </main>
  )
}
