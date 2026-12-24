import { useState } from 'react'
import { Dialog } from '../layout/Dialog'
import { routes } from './routes'

export function MapDialog({ initial, online, onClose, onAsk }: {
  initial: string; online: boolean; onClose: () => void; onAsk: (prompt: string) => void
}) {
  const [code, setCode] = useState(initial)
  const route = routes.find(item => item.code === code)
  return <Dialog label="Peta Online Metro Jabar Trans" onClose={onClose}>
    <section className="map-modal">
      <div className="map-modal-head">
        <div className="map-modal-title"><h3>Peta Online Metro Jabar Trans</h3><span>Peta jalan interaktif · Rute dan titik halte</span></div>
        <button className="close-btn" onClick={onClose} aria-label="Tutup peta">×</button>
      </div>
      <div className="map-route-bar">
        <button className={code === 'ALL' ? 'map-chip active' : 'map-chip'} onClick={() => setCode('ALL')}>Semua</button>
        {routes.map(item => <button key={item.code} className={code === item.code ? 'map-chip active' : 'map-chip'}
          onClick={() => setCode(item.code)}><i style={{ background: item.color }} />{item.code}</button>)}
      </div>
      <div className="map-canvas-wrap">
        {online ? <iframe id="mapFrame" title="Peta jalan dan halte Metro Jabar Trans" src={`/api/map?code=${code}`} />
          : <p className="offline-notice">Peta jalan memerlukan internet. Buka Rute Offline untuk melihat urutan halte yang sudah tersimpan.</p>}
      </div>
      <div className="map-footer">
        <div className="map-selected-info">
          <strong>{route ? `${route.code} · ${route.name}` : 'Semua Rute Aktif (K1–K6 & FD1–FD2)'}</strong>
          <span>{route ? [route.operator, route.hours, route.note].filter(Boolean).join(' · ') : 'Ketuk chip atau garis warna untuk fokus ke satu koridor.'}</span>
        </div>
        <div className="map-footer-actions">
          <button className="btn-secondary" onClick={() => onAsk(route ? `Info rute dan jam operasional MJT ${route.code}` : 'Koridor MJT apa saja yang aktif?')}>Tanya di Chat</button>
          <button className="btn-primary" onClick={onClose}>Selesai</button>
        </div>
      </div>
    </section>
  </Dialog>
}
