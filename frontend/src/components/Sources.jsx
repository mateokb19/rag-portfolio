import { useState } from 'react'

export default function Sources({ sources }) {
  const [open, setOpen] = useState(false)

  return (
    <div className="sources">
      <button className="sources-toggle" onClick={() => setOpen((o) => !o)}>
        {open ? '▾' : '▸'} {sources.length} fuente(s) consultada(s)
      </button>

      {open && (
        <div className="sources-list">
          {sources.map((s) => (
            <div key={s.index} className="source-card">
              <div className="source-head">
                <span className="source-idx">[{s.index}]</span>
                <span className="source-name" title={s.source}>
                  {s.source}
                </span>
                <span className="source-score" title="Similitud coseno">
                  {(s.score * 100).toFixed(0)}%
                </span>
              </div>
              <p className="source-snippet">{s.snippet}</p>
              {s.keywords && (
                <div className="chips">
                  {s.keywords
                    .split(',')
                    .filter(Boolean)
                    .slice(0, 6)
                    .map((k, i) => (
                      <span key={i} className="chip">
                        {k.trim()}
                      </span>
                    ))}
                </div>
              )}
              {s.entities && (
                <p className="source-entities">
                  <strong>Entidades:</strong> {s.entities}
                </p>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
