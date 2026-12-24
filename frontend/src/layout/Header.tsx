export function Header({ mode, dark }: { mode: 'chat' | 'fitur'; dark: boolean }) {
  return (
<header className="topbar">
    <div className="app-tools">
      <button type="button" id="newChat" aria-label="Percakapan baru" title="Percakapan baru">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <path d="M14 4H6a3 3 0 0 0-3 3v8a3 3 0 0 0 3 3h1v3l4-3h6a3 3 0 0 0 3-3v-4" />
          <path d="M19 2v6m-3-3h6M7 9h5m-5 4h9" />
        </svg>
        <span>Chat baru</span>
      </button>
      <button type="button" id="themeToggle" aria-label={dark ? "Mode terang" : "Mode gelap"} title={dark ? "Mode terang" : "Mode gelap"}>{dark ? "☀" : "☾"}</button>
    </div>

    <nav className="mode-switch" role="tablist" aria-label="Pilih mode">
      <button className={mode === "chat" ? "mode-btn active" : "mode-btn"} role="tab" aria-selected={mode === "chat"} data-mode="chat">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
          <path d="M21 15a2 2 0 0 1-2 2H8l-4 4V5a2 2 0 0 1 2-2h13a2 2 0 0 1 2 2z"></path>
        </svg>
        Chat MJT
      </button>
      <button className={mode === "fitur" ? "mode-btn active" : "mode-btn"} role="tab" aria-selected={mode === "fitur"} data-mode="fitur">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
          <rect x="3" y="3" width="7" height="7" rx="2"></rect>
          <rect x="14" y="3" width="7" height="7" rx="2"></rect>
          <rect x="3" y="14" width="7" height="7" rx="2"></rect>
          <rect x="14" y="14" width="7" height="7" rx="2"></rect>
        </svg>
        Fitur MJT
      </button>
    </nav>

    <a className="brand" href="#" aria-label="Tanya MJT">
      <span>Tanya MJT</span>
      <span className="mini-bus-logo" aria-hidden="true">
        <span className="mini-led"></span>
        <span className="mini-visor">
          <span className="mini-eye"></span>
          <span className="mini-eye"></span>
        </span>
        <span className="mini-lights"><i></i><i></i></span>
      </span>
    </a>
  </header>
  )
}
