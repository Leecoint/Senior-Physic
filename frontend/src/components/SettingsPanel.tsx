import {useEffect, useRef, useState} from 'react'
import { Labels } from '../i18n'
import { useSystem } from '../services/system'
import { Icon } from './Icon'

type Props = { system:ReturnType<typeof useSystem>, t:Labels, close:()=>void }
export function SettingsPanel({system,t,close}:Props) {
  const {settings:s, update} = system
  const [full,setFull] = useState(Boolean(document.fullscreenElement))
  const [fullError,setFullError] = useState(false)
  const panel = useRef<HTMLElement>(null)
  useEffect(() => {
    panel.current?.querySelector('button')?.focus()
    const changed = () => setFull(Boolean(document.fullscreenElement))
    document.addEventListener('fullscreenchange',changed)
    return () => document.removeEventListener('fullscreenchange',changed)
  },[])
  async function fullscreen() {
    try {
      if (document.fullscreenElement) await document.exitFullscreen()
      else await document.documentElement.requestFullscreen()
      setFullError(false)
    } catch { setFullError(true) }
  }
  return <div className="backdrop" onPointerDown={e=>{if(e.target === e.currentTarget) close()}}>
    <aside ref={panel} className="panel" role="dialog" aria-modal="true" aria-labelledby="panel-title">
      <header><h2 id="panel-title">{t.settings}</h2><button aria-label={t.close} onClick={close}><Icon name="x"/></button></header>
      <fieldset disabled={!system.ready}>
        {(['wifi','bluetooth'] as const).map(key => {
          const wireless = key === 'wifi'
          const field = wireless ? 'network' : 'paired_device'
          const choices = wireless ? ['SP ONE Studio','Physics Lab','Class 01'] : ['SP Speaker','Studio Headphones']
          return <section key={key}><div className="row"><label htmlFor={key}>{t[key]}</label>
            <button id={key} role="switch" aria-checked={s[key]} className="switch" onClick={()=>update(key,!s[key])}><i/></button></div>
            <label className="row secondary">{wireless ? t.network : t.device}
              <select aria-label={wireless ? t.network : t.device} disabled={!s[key]} value={s[field] ?? ''} onChange={e=>update(field,e.target.value || null)}>
                <option value="">{t.none}</option>{choices.map(v=><option key={v}>{v}</option>)}
              </select></label></section>
        })}
        {(['volume','brightness'] as const).map(key=><label className="slider" key={key}>
          <span>{t[key]}</span><output>{s[key]}%</output><input type="range" min="0" max="100" aria-label={t[key]} value={s[key]} onChange={e=>update(key,Number(e.target.value))}/></label>)}
        <div className="row"><span>{t.language}</span><div className="segments">
          {(['en','zh-CN'] as const).map(lang=><button key={lang} aria-pressed={s.language===lang} onClick={()=>update('language',lang)}>{lang==='en'?'EN':'简体中文'}</button>)}
        </div></div>
      </fieldset>
      <button className="row action" onClick={fullscreen}><Icon name="maximize"/>{full?t.exit:t.fullscreen}</button>
      {fullError && <p role="alert">{t.fullError}</p>}
      <label className="trial">{t.tryInput}<textarea rows={1} inputMode="none" /></label>
      <div role="status">{system.saving && t.saving}</div>
      {system.error && <p role="alert">{t.error} <button onClick={system.retry}>{t.retry}</button></p>}
    </aside></div>
}
