import DOMPurify from 'dompurify'
import { marked } from 'marked'
import { useEffect, useRef } from 'react'
import type { Message } from './useConversation'

function renderAnswer(text: string) {
  const markdown = text.replace(/\]\s+\((?=https?:\/\/)/gi, '](')
  return DOMPurify.sanitize(marked.parse(markdown, { async: false }), {
    ALLOWED_TAGS: ['p', 'br', 'ol', 'ul', 'li', 'strong', 'em', 'a', 'code', 'pre', 'blockquote'],
    ALLOWED_ATTR: ['href', 'start', 'title'],
  })
}

export function ChatMessages({ messages }: { messages: Message[] }) {
  const list = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const scroll = list.current?.closest('.chat-scroll')
    if (scroll) scroll.scrollTop = scroll.scrollHeight
  }, [messages])

  return (
    <div className={`chat-messages${messages.length ? ' has-messages' : ''}`} ref={list} aria-live="polite">
      {messages.map(({ id, role, text, answer }) => {
        const mapCode = answer?.text.match(/\b(?:K[1-6]|FD[12])\b/)?.[0]
        return (
          <div className={`msg ${role}`} key={id}>
            {role === 'bot' && <div className="msg-avatar" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2.1">
                <rect x="4" y="4" width="16" height="13" rx="3" /><path d="M4 11h16" />
              </svg>
            </div>}
            <div className="msg-bubble">
              {answer ? <div dangerouslySetInnerHTML={{ __html: renderAnswer(answer.text) }} /> : text}
              {answer?.sources.length ? <details><summary>Lihat sumber</summary><ul>
                {answer.sources.map((source, index) => <li key={index}>
                  {source.url && /^https?:\/\//i.test(source.url) ? <a href={source.url}>{source.judul}</a> : source.judul}
                </li>)}
              </ul></details> : null}
              {mapCode && <div className="msg-actions"><button className="inline-map-btn" data-open-map={mapCode}>Lihat Peta {mapCode}</button></div>}
            </div>
          </div>
        )
      })}
    </div>
  )
}
