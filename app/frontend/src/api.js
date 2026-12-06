const API_BASE = import.meta.env.VITE_API_BASE ?? ''

export async function predict(lines) {
  const response = await fetch(`${API_BASE}/api/predict`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ lines }),
  })

  const body = await response.json().catch(() => null)

  if (!response.ok) {
    const detail = body?.detail
    const message =
      typeof detail === 'string' ? detail : 'The API could not score this request.'
    throw new Error(message)
  }

  return body
}
