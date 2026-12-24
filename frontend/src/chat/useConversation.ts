import { useEffect, useRef, useState } from 'react'
import { api, ask, type Answer, type Provider, type Quota, type Turn } from '../api'

export type Message = Turn & { id: number; answer?: Answer; pending?: boolean }

export function useConversation() {
  const [messages, setMessages] = useState<Message[]>([])
  const [draft, setDraft] = useState('')
  const [sending, setSending] = useState(false)
  const [quota, setQuota] = useState<Quota | null>(null)
  const [preferred, setPreferred] = useState(() => localStorage.getItem('mjt-provider'))
  const history = useRef<Turn[]>([])
  const request = useRef<AbortController | null>(null)
  const sequence = useRef(0)
  const provider = preferred === 'gemini' || preferred === 'groq' ? preferred : null
  const activeProvider = provider && quota?.models[provider].available ? provider : quota?.defaultProvider ?? null

  async function refreshQuota() {
    try { setQuota(await api<Quota>('quota', { cache: 'no-store' })) }
    catch { setQuota(null) }
  }

  useEffect(() => {
    void refreshQuota()
    window.addEventListener('focus', refreshQuota)
    return () => window.removeEventListener('focus', refreshQuota)
  }, [])

  function selectProvider(provider: Provider) {
    setPreferred(provider)
    localStorage.setItem('mjt-provider', provider)
  }

  function reset() {
    request.current?.abort()
    request.current = null
    history.current = []
    setMessages([])
    setDraft('')
    setSending(false)
  }

  async function send(text: string) {
    const question = text.trim()
    if (!question || question.length > 500 || request.current) return
    const controller = new AbortController()
    request.current = controller
    const user: Message = { id: ++sequence.current, role: 'user', text: question }
    const pending: Message = { id: ++sequence.current, role: 'bot', text: 'Sedang mencari informasi…', pending: true }
    setMessages(current => [...current, user, pending])
    setDraft('')
    setSending(true)
    try {
      const answer = await ask(question, history.current, activeProvider, controller.signal)
      if (request.current !== controller) return
      history.current = [...history.current, { role: 'user', text: question }, { role: 'bot', text: answer.text }].slice(-6) as Turn[]
      setMessages(current => current.map(message => message.id === pending.id
        ? { ...pending, pending: false, text: answer.text, answer } : message))
    } catch (error) {
      if (request.current !== controller) return
      const message = navigator.onLine && error instanceof Error
        ? error.message : 'Chat AI memerlukan koneksi internet. Coba lagi saat tersambung.'
      setMessages(current => current.map(item => item.id === pending.id
        ? { ...pending, pending: false, text: message } : item))
      setDraft(question)
    } finally {
      if (request.current === controller) {
        request.current = null
        setSending(false)
        void refreshQuota()
      }
    }
  }

  return { messages, draft, setDraft, sending, quota, activeProvider, selectProvider, reset, send }
}
