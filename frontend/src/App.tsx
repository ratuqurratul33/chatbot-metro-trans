import { useEffect, useState, type MouseEvent } from 'react'
import { api, type Features, type Mode } from './api'
import { ChatView } from './chat/ChatView'
import { ChatMessages } from './chat/ChatMessages'
import { ModelPicker } from './chat/ModelPicker'
import { useConversation } from './chat/useConversation'
import { FeatureHub } from './features/FeatureHub'
import { InfoDialog, type Feature } from './features/InfoDialog'
import { MapDialog } from './features/MapDialog'
import type { Route } from './features/routes'
import { Header } from './layout/Header'

export function App() {
  const [mode, setMode] = useState<Mode>('chat')
  const [dark, setDark] = useState(() => localStorage.getItem('mjt-theme') === 'dark')
  const [info, setInfo] = useState<Feature | Route | null>(null)
  const [map, setMap] = useState<string | null>(null)
  const [data, setData] = useState<Features | null>(null)
  const [loading, setLoading] = useState(false)
  const [online, setOnline] = useState(navigator.onLine)
  const chat = useConversation()
  const hour = new Date().getHours()
  const greeting = hour < 11 ? 'Selamat pagi!' : hour < 15 ? 'Selamat siang!' : hour < 18 ? 'Selamat sore!' : 'Selamat malam!'

  useEffect(() => {
    document.documentElement.dataset.theme = dark ? 'dark' : 'light'
    localStorage.setItem('mjt-theme', dark ? 'dark' : 'light')
  }, [dark])

  useEffect(() => {
    const sync = () => setOnline(navigator.onLine)
    window.addEventListener('online', sync)
    window.addEventListener('offline', sync)
    return () => {
      window.removeEventListener('online', sync)
      window.removeEventListener('offline', sync)
    }
  }, [])

  function changeMode(next: Mode) {
    setMode(next)
    window.scrollTo(0, 0)
  }

  function send(prompt: string) {
    setInfo(null)
    setMap(null)
    changeMode('chat')
    void chat.send(prompt)
  }

  async function openFeature(feature: Feature) {
    setInfo(feature)
    if (data || loading) return
    setLoading(true)
    try { setData(await api<Features>('features')) }
    catch { setData(null) }
    finally { setLoading(false) }
  }

  function handleClick(event: MouseEvent<HTMLDivElement>) {
    if (!(event.target instanceof Element)) return
    const button = event.target.closest('button')
    if (!button) return
    const { mode: next, openMap, prompt, feature } = button.dataset
    if (button.id === 'newChat') { chat.reset(); changeMode('chat') }
    if (button.id === 'themeToggle') setDark(current => !current)
    if (next === 'chat' || next === 'fitur') changeMode(next)
    if (openMap) setMap(openMap)
    if (prompt) send(prompt)
    if (feature === 'offline' || feature === 'faq' || feature === 'gambar') void openFeature(feature)
  }

  return <div className="app-shell" onClick={handleClick}>
    <Header mode={mode} dark={dark} />
    <main>
      {!online && <p className="offline-notice" role="status">Mode offline · FAQ dan data rute yang sudah tersimpan tetap bisa dibuka.</p>}
      <ChatView active={mode === 'chat'} hasMessages={chat.messages.length > 0} greeting={greeting}
        draft={chat.draft} onDraft={chat.setDraft} sending={chat.sending}
        onSubmit={event => { event.preventDefault(); send(chat.draft) }}
        messages={<ChatMessages messages={chat.messages} />}
        modelPicker={<ModelPicker quota={chat.quota} provider={chat.activeProvider} onSelect={chat.selectProvider} />} />
      <FeatureHub active={mode === 'fitur'} onRoute={setInfo} />
    </main>
    <footer className="app-credits">
      <a href="https://wa.me/6282121211800" aria-label="WhatsApp CS Metro Jabar Trans">WhatsApp CS</a>
      <span>Dibuat oleh <a href="https://github.com/ratuquratul33">ratuquratul33</a> dan <a href="https://github.com/yuliaaln">yuliaaln</a></span>
    </footer>
    {info && <InfoDialog content={info} data={data} loading={loading} onClose={() => setInfo(null)}
      onMap={code => { setInfo(null); setMap(code) }} onAsk={send} />}
    {map && <MapDialog initial={map} online={online} onClose={() => setMap(null)} onAsk={send} />}
  </div>
}
