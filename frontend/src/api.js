const BASE = '/api'

async function handle(res) {
  if (!res.ok) {
    let detail = res.statusText
    try {
      const data = await res.json()
      detail = data.detail || detail
    } catch {
      /* respuesta sin JSON */
    }
    throw new Error(detail)
  }
  return res.json()
}

const json = (method, body) => ({
  method,
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(body),
})

export const getConfig = () => fetch(`${BASE}/config`).then(handle)

export const listDocuments = () => fetch(`${BASE}/documents`).then(handle)

export const resetDocuments = () =>
  fetch(`${BASE}/documents`, { method: 'DELETE' }).then(handle)

export const deleteDocument = (docId) =>
  fetch(`${BASE}/documents/${docId}`, { method: 'DELETE' }).then(handle)

export const ingestText = (text, source) =>
  fetch(`${BASE}/ingest/text`, json('POST', { text, source })).then(handle)

export const ingestUrl = (url) =>
  fetch(`${BASE}/ingest/url`, json('POST', { url })).then(handle)

export const ingestFile = (file) => {
  const fd = new FormData()
  fd.append('file', file)
  return fetch(`${BASE}/ingest/file`, { method: 'POST', body: fd }).then(handle)
}

export const query = (question, provider, topK) =>
  fetch(
    `${BASE}/query`,
    json('POST', { question, provider, top_k: topK })
  ).then(handle)
