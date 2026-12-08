import { FormEvent, useEffect, useRef, useState } from 'react'
import { copy, Language } from '../i18n'
import { resourceCopy, ResourceLabels } from '../i18n/resources'
import { Catalog, Collection, Item, library } from '../services/resources'
import { Icon } from '../components/Icon'
import { MediaPreview } from '../components/MediaPreview'
import { PageHeader } from '../components/PageHeader'
import '../styles/resources.css'

const icons={pdf:'file-text',image:'image',video:'film',audio:'music'}
function Join({t,close}:{t:ResourceLabels,close:()=>void}) {
  const [code,setCode]=useState('')
  const [sending,setSending]=useState(false)
  const [result,setResult]=useState('')
  const dialog=useRef<HTMLDivElement>(null)
  useEffect(()=>{
    dialog.current?.focus()
    function keys(e:KeyboardEvent) {
      if(e.key==='Escape') close()
      if(e.key!=='Tab') return
      const controls=Array.from(document.querySelectorAll<HTMLElement>(
        '.join-box button:enabled,.join-box input,.keyboard button:enabled'))
      const first=controls[0],last=controls[controls.length-1]
      if((e.shiftKey && (document.activeElement===first || document.activeElement===dialog.current)) ||
         (!e.shiftKey && document.activeElement===last)){
        e.preventDefault();(e.shiftKey?last:first)?.focus()
      }
    }
    document.addEventListener('keydown',keys)
    return ()=>document.removeEventListener('keydown',keys)
  },[close])
  async function submit(e:FormEvent) {
    e.preventDefault()
    if(!code.trim() || sending) return
    if(document.activeElement instanceof HTMLInputElement) document.activeElement.blur()
    setSending(true)
    try {setResult(t[(await library.join(code.trim())).status])} catch {setResult(t.syncError)}
    finally {setSending(false)}
  }
  return <div className="join-overlay" onPointerDown={e=>{if(e.target===e.currentTarget) close()}}>
    <div className="join-box" ref={dialog} tabIndex={-1} role="dialog" aria-modal="true" aria-labelledby="join-heading">
      <header><h2 id="join-heading">{t.join}</h2><button aria-label={t.close} onClick={close}><Icon name="x"/></button></header>
      <form onSubmit={submit}><label>{t.code}<input inputMode="none" maxLength={128} value={code}
        onChange={e=>{setCode(e.target.value);setResult('')}}/></label>
        <button className="outlined" disabled={sending || !code.trim()} onMouseDown={e=>e.preventDefault()}>{t.submit}</button></form>
      <p role="status">{result}</p>
    </div></div>
}

export function Resources({language,volume}:{language:Language,volume:number}) {
  const t=resourceCopy[language], common=copy[language]
  const [catalog,setCatalog]=useState<Catalog|null>(null)
  const [group,setGroup]=useState<number|null>(null)
  const [preview,setPreview]=useState<Item|null>(null)
  const [join,setJoin]=useState(false)
  const [error,setError]=useState(false)
  const [busy,setBusy]=useState<number|null>(null)
  const trigger=useRef<HTMLButtonElement>(null)
  const list=useRef<HTMLDivElement>(null)
  const origin=useRef<HTMLElement|null>(null)
  const title=(entry:Collection)=>language==='en'?entry.title:entry.zh
  async function load(){
    try{setCatalog(await library.catalog());setError(false)}catch{setError(true)}
  }
  useEffect(()=>{void load()},[])
  async function save(item:Item) {
    setBusy(item.id)
    try {
      const {downloaded}=await library.offline(item.id,!item.downloaded)
      setCatalog(old=>old && {...old,items:old.items.map(row=>row.id===item.id?{...row,downloaded}:row)})
      setError(false)
    } catch {setError(true)}
    finally {setBusy(null)}
  }
  function open(item:Item,button:HTMLElement){origin.current=button;setPreview(item)}
  function closePreview(){setPreview(null);requestAnimationFrame(()=>origin.current?.focus())}
  function select(id:number|null){setGroup(id);if(list.current) list.current.scrollTop=0}
  const selected=catalog?.collections.find(c=>c.id===group)
  const visible=catalog?.items.filter(i=>group===null?i.downloaded || i.group===null:i.group===group) ?? []
  return <main className="subpage screen library-screen">
    <PageHeader home={common.home} title={common.resources}>{!preview && <button ref={trigger} aria-haspopup="dialog" onClick={()=>setJoin(true)}>{t.join}</button>}</PageHeader>
    <div className="resource-list" ref={list} hidden={!!preview}>
      {error && <p role="alert">{t.syncError} <button onClick={load}>{t.retry}</button></p>}
      {!catalog && !error && <p>{t.loading}</p>}
      {catalog && (selected ? <div className="collection-heading">
        <button onClick={()=>select(null)}><Icon name="chevron-left"/>{t.back}</button><h2>{title(selected)}</h2></div> :
        <><h2>{t.cloud}</h2>{catalog.collections.map(c=><button key={c.id} className="resource-row" onClick={()=>select(c.id)}>
          <Icon name="folder"/><span>{title(c)}</span><small>{t.documents(catalog.items.filter(i=>i.group===c.id).length)}</small><Icon name="chevron-right"/>
        </button>)}<h2>{t.device}</h2></>)}
      {visible.map(item=><div className="resource-line" key={item.id}>
        <button className="resource-row" disabled={group!==null && !item.downloaded}
          onClick={e=>open(item,e.currentTarget)}>
          <Icon name={icons[item.kind]}/><span>{title(item)}</span>
          <small>{item.group!==null && item.downloaded?t.downloaded:t[item.kind]}</small>
          {(group===null || item.downloaded) && <Icon name="chevron-right"/>}
        </button>
        {group!==null && <button className="offline-action outlined" disabled={busy!==null} onClick={()=>save(item)}>
          {item.downloaded?t.remove:t.download}</button>}
      </div>)}
    </div>
    {preview && <MediaPreview key={preview.id} item={preview} t={t} title={title(preview)} close={closePreview} volume={volume}/>}
    {join && <Join t={t} close={()=>{setJoin(false);requestAnimationFrame(()=>trigger.current?.focus())}}/>}
  </main>
}
