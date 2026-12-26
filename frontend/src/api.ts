export type Provider = 'gemini' | 'groq'
export type Mode = 'chat' | 'fitur'

export type Source = { judul: string; url?: string }
export type Answer = { text: string; html: string; sources: Source[] }
export type Turn = { role: 'user' | 'bot'; text: string }
export type Quota = {
  retrieval?: 'bm25'
  limit: number
  remaining: Record<string, number>
  defaultProvider: Provider
  models: Record<Provider, { label: string; model: string; available: boolean }>
}
export type Features = {
  faq: { question: string; answer: string }[]
  images: string[]
  offline: { code: string; direction: string; stops: string[] }[]
}

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`/api/${path}`, init)
  const data = await response.json()
  if (!response.ok) throw new Error(data.error || 'Data belum bisa dimuat.')
  return data as T
}

export function ask(question: string, history: Turn[], provider: Provider | null, signal: AbortSignal) {
  return api<Answer>('chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, history: history.slice(-6), provider }),
    signal,
  })
}
