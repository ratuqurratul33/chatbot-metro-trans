import { useState } from 'react'
import { routes, type Route } from './routes'

export function FeatureHub({active, onRoute}: {active: boolean; onRoute: (route: Route) => void}) {
  const [filter, setFilter] = useState('all')
  return (
<section className={active ? "view active" : "view"} id="view-fitur" aria-label="Fitur MJT">
      <div className="hub-wrap">
        <button className="map-hero" data-open-map="ALL">
          <svg className="map-hero-bg" viewBox="0 0 360 180" fill="none" aria-hidden="true">
            <path d="M10 150 C80 120, 120 40, 210 55 S300 130, 350 90" stroke="#00A64F" strokeWidth="5" strokeLinecap="round" opacity="0.8" />
            <path d="M-10 85 C70 95, 130 90, 220 75 S310 55, 365 40" stroke="#ED1C24" strokeWidth="5" strokeLinecap="round" opacity="0.8" />
            <path d="M60 175 C115 110, 165 115, 215 80 S290 15, 340 25" stroke="#EC008C" strokeWidth="5" strokeLinecap="round" opacity="0.85" />
            <path d="M40 25 C120 55, 180 135, 310 150" stroke="#38BDF8" strokeWidth="4" strokeLinecap="round" stroke-dasharray="8 8" opacity="0.7" />
            <circle cx="210" cy="55" r="6" fill="#fff" />
            <circle cx="215" cy="80" r="6" fill="#fff" />
            <circle cx="155" cy="112" r="5" fill="#7dd3fc" />
          </svg>
          <div className="map-hero-content">
            <span className="map-hero-badge">POP-UP INTERAKTIF · K1–K6 &amp; FD1–FD2</span>
            <h2>Peta Online MJT</h2>
            <p>Lihat lintasan berwarna, fokus per rute, cek jam operasional, lalu langsung tanya ke Chat MJT.</p>
          </div>
          <span className="map-hero-cta">
            Buka Peta
            <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
              <path d="M5 12h14"></path>
              <path d="m12 5 7 7-7 7"></path>
            </svg>
          </span>
        </button>

        <div className="bento-trio">
          <button className="bento-card" data-feature="offline" data-tip="Skema halte K1–K6 tanpa internet">
            <span className="bento-icon" style={{"background": "#e0e7ff", "color": "#4338ca"}}>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                <polyline points="7 10 12 15 17 10"></polyline>
                <line x1="12" y1="15" x2="12" y2="3"></line>
              </svg>
            </span>
            <div className="bento-title">Rute Offline</div>
          </button>

          <button className="bento-card" data-feature="faq" data-tip="12 tanya jawab resmi MJT">
            <span className="bento-icon" style={{"background": "#f3e8ff", "color": "#7e22ce"}}>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="12" r="9"></circle>
                <path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3"></path>
                <line x1="12" y1="17" x2="12.01" y2="17"></line>
              </svg>
            </span>
            <div className="bento-title">FAQ Resmi</div>
          </button>

          <button className="bento-card" data-feature="gambar" data-tip="Foto &amp; infografis tiap jalur">
            <span className="bento-icon" style={{"background": "#dcfce7", "color": "#15803d"}}>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="3" y="3" width="18" height="18" rx="3"></rect>
                <circle cx="8.5" cy="8.5" r="1.5"></circle>
                <path d="m21 15-5-5L5 21"></path>
              </svg>
            </span>
            <div className="bento-title">Gambar Rute</div>
          </button>
        </div>

        <div>
          <div className="section-head">
            <h3>Koridor &amp; Feeder</h3>
            <div className="filter-pills">
              <button className={filter === "all" ? "filter-pill active" : "filter-pill"} onClick={() => setFilter("all")}>Semua</button>
              <button className={filter === "koridor" ? "filter-pill active" : "filter-pill"} onClick={() => setFilter("koridor")}>Koridor (6)</button>
              <button className={filter === "feeder" ? "filter-pill active" : "filter-pill"} onClick={() => setFilter("feeder")}>Feeder (2)</button>
            </div>
          </div>
          <div className="route-grid">
          {routes.filter(route => filter === 'all' || route.type === filter).map(route => (
            <div className="route-card" key={route.code}>
              <span className="route-chip" style={{ background: route.color }}>{route.code}</span>
              <button className="route-meta-wrap route-detail" onClick={() => onRoute(route)}>
                <span className="route-name">{route.name}</span>
                <span className="route-sub">{route.operator} · {route.hours}</span>
              </button>
              <button className="route-pin-btn" data-open-map={route.code} aria-label={`Lihat peta ${route.code}`}>
                <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z" />
                  <circle cx="12" cy="10" r="2.5" />
                </svg>
              </button>
            </div>
          ))}
        </div>
        </div>
      </div>
    </section>
  )
}
