import { createRoot } from 'react-dom/client'
import { registerSW } from 'virtual:pwa-register'
import { App } from './App'
import './styles/base.css'
import './styles/chat.css'
import './styles/features.css'
import './styles/dialogs.css'
import './styles/responsive.css'
import './styles/app.css'

createRoot(document.getElementById('root')!).render(<App />)
registerSW()
