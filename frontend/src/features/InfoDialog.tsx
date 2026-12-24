import { useState } from 'react'
import DOMPurify from 'dompurify'
import { Dialog } from '../layout/Dialog'
import type { Features } from '../api'
import { routes, type Route } from './routes'

const featureInfo = {
  offline: { title: 'Rute Offline (Skema Halte)', prompt: 'Halte penting apa saja di koridor K1 sampai K6?' },
  faq: { title: 'FAQ Resmi MJT', prompt: 'Apa saja aturan naik bus Metro Jabar Trans?' },
  gambar: { title: 'Gambar Rute', prompt: 'Koridor MJT apa saja yang aktif saat ini?' },
}

export type Feature = keyof typeof featureInfo

function FeatureContent({ feature, data }: { feature: Feature; data: Features }) {
  const [query, setQuery] = useState('')
  if (feature === 'faq') {
    const term = query.trim().toLowerCase()
    const filtered = data.faq.filter(item => (item.question + DOMPurify.sanitize(item.answer, { ALLOWED_TAGS: [] })).toLowerCase().includes(term))
    return <>
      <p className="feature-intro">Cari topik atau pilih pertanyaan untuk membaca jawaban resmi.</p>
      <input type="search" className="feature-search" aria-label="Cari FAQ" placeholder="Cari tarif, pembayaran, atau aturan…" value={query} onChange={event => setQuery(event.target.value)} />
      {filtered.map(item => <details className="feature-entry" key={item.question}>
        <summary>{item.question}</summary>
        <div className="faq-answer" dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(item.answer) }} />
      </details>)}
      {!filtered.length && <p className="feature-intro">Tidak ada FAQ yang cocok.</p>}
    </>
  }

  if (feature === 'offline') return <>
    <p className="feature-intro">Pilih koridor dan arah perjalanan untuk melihat urutan halte.</p>
    {routes.filter(route => route.type === 'koridor').map(route => <details className="feature-entry" key={route.code}>
      <summary><RouteCode route={route} />{route.name}</summary>
      {data.offline.filter(item => item.code === route.code).map(item => <details className="feature-entry" key={item.direction}>
        <summary>Arah {item.direction}</summary>
        <ol>{item.stops.map((stop, index) => <li key={index}>{stop}</li>)}</ol>
      </details>)}
      <p><a href={`/api/offline?code=${route.code}`}>Unduh kedua arah</a></p>
    </details>)}
  </>

  return <>
    <p className="feature-intro">Pilih gambar untuk melihat skema dalam ukuran penuh.</p>
    <div className="route-gallery">
      {routes.filter(route => data.images.includes(route.code)).map(route => <a key={route.code}
        href={`/api/image?code=${route.code}`} target="_blank" rel="noopener">
        <RouteCode route={route} />{route.name}
        <img loading="lazy" src={`/api/image?code=${route.code}`} alt={`Skema ${route.code}`} />
      </a>)}
    </div>
  </>
}

function RouteCode({ route }: { route: Route }) {
  return <span className="feature-code" style={{ backgroundColor: `${route.color}29` }}>{route.code}</span>
}

type Props = {
  content: Feature | Route; data: Features | null; loading: boolean
  onClose: () => void; onMap: (code: string) => void; onAsk: (prompt: string) => void
}

export function InfoDialog({ content, data, loading, onClose, onMap, onAsk }: Props) {
  const route = typeof content === 'string' ? null : content
  const feature = typeof content === 'string' ? content : null
  const title = route ? `${route.code} · ${route.name}` : featureInfo[feature!].title
  const prompt = route ? `Info rute dan jam operasional MJT ${route.code}` : featureInfo[feature!].prompt
  return <Dialog label={title} onClose={onClose}>
    <section className="info-sheet">
      <header className="info-sheet-head"><h3>{title}</h3><button className="close-btn" onClick={onClose} aria-label="Tutup">×</button></header>
      <div className="info-sheet-body" id="infoBody">
        {route && <>
          <p><strong>Operator:</strong> {route.operator}</p>
          <p><strong>Jam operasional:</strong> {route.hours}</p>
          {route.note && <div className="info-note">{route.note}</div>}
        </>}
        {feature && (data ? <FeatureContent feature={feature} data={data} />
          : <p>{loading ? 'Memuat…' : 'Data belum tersedia. Buka fitur ini saat tersambung untuk menyimpannya.'}</p>)}
      </div>
      <div className="map-footer-actions">
        <button className="btn-secondary" onClick={() => onMap(route?.code ?? 'ALL')}>Lihat di Peta</button>
        <button className="btn-primary" onClick={() => onAsk(prompt)}>Tanya di Chat MJT</button>
      </div>
    </section>
  </Dialog>
}
