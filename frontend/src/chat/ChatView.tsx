import type { FormEventHandler, ReactNode } from 'react'

type Props = {
  active: boolean; hasMessages: boolean; greeting: string; messages: ReactNode
  modelPicker: ReactNode; draft: string; onDraft: (value: string) => void
  onSubmit: FormEventHandler<HTMLFormElement>; sending: boolean
}

export function ChatView({ active, hasMessages, greeting, messages, modelPicker, draft, onDraft, onSubmit, sending }: Props) {
  return (
<section className={active ? "view active" : "view"} id="view-chat" aria-label="Chat MJT">
      <div className="chat-scroll">
      <div className="chat-hero" id="chatWelcome" hidden={hasMessages}>
        <div className="ai-bus-stage" aria-hidden="true">
          <div className="ai-bus-aura"></div>
          <div className="bus-mirror left"></div>
          <div className="bus-mirror right"></div>
          <div className="ai-bus-body">
            <div className="bus-led"></div>
            <div className="bus-visor">
              <span className="bus-eye"></span>
              <span className="bus-eye"></span>
            </div>
            <div className="bus-lights">
              <span className="headlight"></span>
              <span className="bumper-glow"></span>
              <span className="headlight"></span>
            </div>
          </div>
          <div className="ai-bus-shadow"></div>
        </div>

        <p className="welcome-eyebrow" id="greetingText">{greeting}</p>
        <h1 className="welcome-title">Mau naik MJT ke mana?</h1>
        <p className="welcome-sub">Tanya rute, halte, tarif, atau buka peta interaktif Metro Jabar Trans Bandung Raya.</p>
      </div>

        <div className="quick-trio" id="quickTrio" hidden={hasMessages}>
          <button className="trio-card" data-prompt="Apa itu MJT dan apa perbedaan koridor dengan feeder?">
            <span className="trio-icon" style={{"background": "#e0e7ff", "color": "#4338ca"}} aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="4" y="4" width="16" height="13" rx="3"></rect>
                <path d="M4 11h16M8 17l-1 3M16 17l1 3"></path>
              </svg>
            </span>
            <span className="trio-title">Apa itu MJT &amp; perbedaannya</span>
          </button>

          <button className="trio-card" data-prompt="Dari UNPAD Jatinangor ke Istana Plaza naik apa?">
            <span className="trio-icon" style={{"background": "#e0f2fe", "color": "#0284c7"}} aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="6" cy="18" r="2.5"></circle>
                <circle cx="18" cy="6" r="2.5"></circle>
                <path d="M8.5 18H13a3 3 0 0 0 0-6h-2a3 3 0 0 1 0-6h4.5"></path>
              </svg>
            </span>
            <span className="trio-title">Cari rute</span>
          </button>

          <button className="trio-card" data-prompt="Berapa tarif MJT dan bagaimana cara bayarnya?">
            <span className="trio-icon" style={{"background": "#dcfce7", "color": "#059669"}} aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="3" y="5" width="18" height="14" rx="2.5"></rect>
                <path d="M3 10h18"></path>
              </svg>
            </span>
            <span className="trio-title">Tarif &amp; cara bayar</span>
          </button>
        </div>

      {messages}
      </div>

      <div className="composer-wrap">
        <form className="composer-box" onSubmit={onSubmit}>
          <div className="composer-row">
            <input type="text" id="chatInput" value={draft} onChange={event => onDraft(event.target.value)} maxLength={500} placeholder="Contoh: dari UNPAD Jatinangor ke Istana Plaza naik apa?" autoComplete="off" />
            <button type="submit" className="send-btn" disabled={sending} aria-label="Kirim pesan">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
                <path d="M5 12h14"></path>
                <path d="m12 5 7 7-7 7"></path>
              </svg>
            </button>
          </div>
          <div className="composer-tools">
            {modelPicker}
            <button type="button" className="tool-pill map-pill" data-open-map="ALL">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
                <polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"></polygon>
              </svg>
              Buka Peta Online
            </button>
          </div>
        </form>

        <p className="footnote">Peta Online tersedia di Chat dan Fitur MJT.</p>
      </div>
    </section>
  )
}
