import { createRoot } from 'react-dom/client'
import { useEffect, useState } from 'react'
import { Brand } from './components/Brand'
import './styles/base.css'

function App() {
  const [language, setLanguage] = useState('en')
  const [connected, setConnected] = useState<boolean | null>(null)
  useEffect(() => {
    fetch('/api/system')
      .then(async response => {
        if (!response.ok) throw new Error(String(response.status))
        const settings = await response.json()
        setLanguage(settings.language)
        document.documentElement.lang = settings.language
        setConnected(true)
      })
      .catch(() => setConnected(false))
  }, [])

  const chinese = language === 'zh-CN'
  return <main>
    <header><Brand /></header>
    <section>
      <h1>SP ONE</h1>
      <p role="status">{connected === null ? '…' : connected
        ? (chinese ? '本地服务已就绪' : 'Local service ready')
        : (chinese ? '本地服务不可用' : 'Local service unavailable')}</p>
    </section>
  </main>
}

createRoot(document.getElementById('root')!).render(<App />)
