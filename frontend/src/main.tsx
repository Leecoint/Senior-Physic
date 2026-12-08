import { createRoot } from 'react-dom/client'
import { useEffect, useRef, useState } from 'react'
import { Todo } from './pages/Todo'
import { Apps } from './pages/Apps'
import { Study } from './pages/Study'
import { Home, destinations, Page } from './pages/Home'
import { SettingsPanel } from './components/SettingsPanel'
import { Keyboard } from './components/Keyboard'
import { Resources } from './pages/Resources'
import { PageHeader } from './components/PageHeader'
import { copy } from './i18n'
import { useSystem } from './services/system'
import './styles/base.css'

function route():Page {
  return destinations.find(item=>location.hash === '#/'+item.page)?.page ?? 'home'
}
function App() {
  const system = useSystem()
  const {language,brightness} = system.settings
  const t = copy[language]
  const leaveGuard=useRef<null|(()=>Promise<boolean>)>(null)
  const [page,setPage] = useState(route)
  const [panel,setPanel] = useState(false)
  const close = () => {setPanel(false); requestAnimationFrame(()=>document.getElementById('status')?.focus())}
  useEffect(()=>{
    const change = async () => {
      const target=location.hash
      if(leaveGuard.current && !(await leaveGuard.current())){
        if(location.hash===target) history.replaceState(null,'','#/todo')
        return
      }
      if(location.hash===target){setPage(route());setPanel(false)}
    }
    window.addEventListener('hashchange',change)
    return ()=>window.removeEventListener('hashchange',change)
  },[])
  useEffect(()=>{document.documentElement.lang=language;document.title=t[page]+' · SP ONE'},[language,page,t])
  useEffect(()=>{
    if (!panel) return
    function keys(event:KeyboardEvent) {
      if(event.key==='Escape') close()
      if(event.key==='Tab') {
        const controls = Array.from(document.querySelectorAll<HTMLElement>(
          '.panel button:enabled, .panel select:enabled, .panel input:enabled, .panel textarea:enabled, .keyboard button:enabled'))
        const end = event.shiftKey ? controls[0] : controls[controls.length-1]
        if(document.activeElement===end) {
          event.preventDefault()
          controls[event.shiftKey ? controls.length-1 : 0]?.focus()
        }
      }
    }
    document.addEventListener('keydown',keys)
    return ()=>document.removeEventListener('keydown',keys)
  },[panel])
  return <>
    {page==='home' ? <Home settings={system.settings} open={()=>setPanel(true)}/> :
      page==='todo' ? <Todo language={language} guard={leaveGuard}/> :
      page==='apps' ? <Apps language={language}/> :
      page==='resources' ? <Resources language={language} volume={system.settings.volume}/> :
      <main className={page==='study'?'subpage screen study-screen':'subpage screen'} key={page}><PageHeader home={t.home} title={t[page]}/>{page==='study' && <Study language={language}/>}</main>}
    {panel && <SettingsPanel t={t} system={system} close={close}/>}
    <Keyboard language={language}/>
    <div className="dimmer" aria-hidden="true" style={{opacity:0.72*(1-brightness/100)}}/>
  </>
}
createRoot(document.getElementById('root')!).render(<App />)
