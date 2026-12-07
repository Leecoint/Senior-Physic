import { useState, useEffect } from 'react'
import { Brand } from '../components/Brand'
import { Icon } from '../components/Icon'
import { copy, formatDate, Language } from '../i18n'
import { Settings } from '../services/system'

export const destinations = [
  {page:'study', icon:'graduation-cap', subtitle:'mechanics'},
  {page:'todo', icon:'square-check', subtitle:'plan'},
  {page:'resources', icon:'layers', subtitle:'fresh'},
  {page:'apps', icon:'layout-grid', subtitle:'brand'},
] as const
export type Page = 'home' | typeof destinations[number]['page']

function Clock({language}: {language:Language}) {
  const [now, setNow] = useState(() => new Date())
  useEffect(() => {
    let timer: number
    function tick() {
      const date = new Date()
      setNow(date)
      timer = window.setTimeout(tick, 1000 - date.getMilliseconds())
    }
    tick()
    return () => clearTimeout(timer)
  }, [])
  const two = (value:number) => String(value).padStart(2,'0')
  return <div className="clock"><time dateTime={now.toISOString()}>
    {two(now.getHours())}:{two(now.getMinutes())}<small>{two(now.getSeconds())}</small>
  </time><div className="date">{formatDate(now,language)}</div></div>
}

export function Home({settings, open}: {settings:Settings, open:()=>void}) {
  const t = copy[settings.language]
  return <main className="home screen">
    <header className="home-header"><Brand />
      <button id="status" aria-label={t.settings} aria-haspopup="dialog" onClick={open}>
        <span className={settings.wifi && !settings.network ? 'unpaired' : ''}><Icon name={settings.wifi ? 'wifi' : 'wifi-off'}/></span>
        <span className={settings.bluetooth && !settings.paired_device ? 'unpaired' : ''}><Icon name={!settings.bluetooth ? 'bluetooth-off' : settings.paired_device ? 'bluetooth-connected' : 'bluetooth'}/></span>
        {settings.battery}% <Icon name="battery-full"/>
      </button>
    </header>
    <div className="dashboard">
      <Clock language={settings.language}/>
      {destinations.map(({page,icon,subtitle}) => <a className={'entry '+page} key={page} href={'#/'+page}>
        <Icon name={icon}/><span>{t[page]}<small>{t[subtitle]}</small></span>
      </a>)}
    </div>
  </main>
}
