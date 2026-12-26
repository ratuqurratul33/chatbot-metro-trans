import { useEffect, useRef } from 'react'
import type { Provider, Quota } from '../api'

const modelNames: Record<string, string> = {
  'gemini-3.5-flash-lite': 'Google Gemini 3.5 Flash-Lite',
  'openai/gpt-oss-20b': 'OpenAI GPT-OSS 20B',
}

type Props = { quota: Quota | null; provider: Provider | null; onSelect: (provider: Provider) => void }

export function ModelPicker({ quota, provider, onSelect }: Props) {
  const picker = useRef<HTMLDetailsElement>(null)
  const active = provider && quota?.models[provider]

  useEffect(() => {
    function closeOutside(event: PointerEvent) {
      const menu = picker.current
      if (menu?.open && !event.composedPath().includes(menu)) menu.open = false
    }

    document.addEventListener('pointerdown', closeOutside)
    return () => document.removeEventListener('pointerdown', closeOutside)
  }, [])

  function close() {
    if (picker.current) picker.current.open = false
    picker.current?.querySelector('summary')?.focus()
  }
  return (
    <details className="model-picker" ref={picker} onKeyDown={event => {
      if (event.key === 'Escape' && picker.current?.open) close()
    }}>
      <summary>{active ? `${active.label} · ${quota!.remaining[active.label]}/${quota!.limit}` : 'Model AI'}</summary>
      <div className="model-menu">
        <div className="model-menu-heading">
          <strong>Pilih model AI</strong>
          <button type="button" className="model-menu-close" aria-label="Tutup pemilih model" onClick={close}>×</button>
        </div>
        {quota ? (Object.keys(quota.models) as Provider[]).map(key => {
          const model = quota.models[key]
          return (
            <label className="model-option" key={key}>
              <input type="radio" name="ai-provider" checked={key === provider} disabled={!model.available}
                onChange={() => {
                  onSelect(key)
                  close()
                }} />
              <span>{model.label} · {quota.remaining[model.label]}/{quota.limit}
                <small>{modelNames[model.model] ?? model.model}</small>
                {model.model && modelNames[model.model] && <small>{model.model}</small>}
                {!model.available && <small>Belum dikonfigurasi</small>}
              </span>
            </label>
          )
        }) : <p>Informasi model belum tersedia.</p>}
        <p>Kuota direset pukul 00.00 WIB. {quota?.retrieval === 'bm25'
          ? 'Pencarian informasi dan rute lokal tidak memakai kuota model.'
          : 'Pencarian RAG juga memakai kuota Gemini untuk embedding.'}</p>
      </div>
    </details>
  )
}
