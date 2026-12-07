import { FormEvent, useEffect, useLayoutEffect, useRef, useState } from 'react'
import { Icon } from '../components/Icon'
import { MathText } from '../components/MathText'
import { HoldButton, useReading } from '../components/StudyVoice'
import { Language } from '../i18n'
import { studyCopy } from '../i18n/study'
import { Chat, chats, Message, streamReply } from '../services/study'
import '../styles/study.css'

type Props = {language:Language}

export function Study({language}:Props) {
  const t=studyCopy[language]
  const [items,setItems]=useState<Chat[]>([])
  const [active,setActive]=useState<number|null>(null)
  const [busy,setBusy]=useState(true)
  const [error,setError]=useState(false)
  const alive=useRef(true)
  function select(id:number|null) {
    setActive(id)
    if(id!==null) localStorage.setItem('study.current',String(id))
    else localStorage.removeItem('study.current')
  }
  async function load() {
    setBusy(true)
    try {
      const list=await chats.list()
      if(!alive.current) return
      setItems(list)
      const remembered=Number(localStorage.getItem('study.current'))
      select(list.some(c=>c.id===remembered)?remembered:list[0]?.id ?? null)
      setError(false)
    } catch {if(alive.current) setError(true)}
    finally {if(alive.current) setBusy(false)}
  }
  useEffect(()=>{alive.current=true;void load();return ()=>{alive.current=false}},[])
  async function change(remove?:number) {
    setBusy(true)
    try {
      if(remove===undefined) {
        const chat=await chats.create()
        if(!alive.current) return
        setItems(list=>[chat,...list]);select(chat.id)
      } else {
        await chats.remove(remove)
        if(!alive.current) return
        const rest=items.filter(item=>item.id!==remove)
        setItems(rest)
        if(remove===active) select(rest[0]?.id ?? null)
      }
      setError(false)
    } catch {setError(true)}
    finally {if(alive.current) setBusy(false)}
  }
  return <div className="study-layout">
    <aside className="chat-sidebar">
      <button className="new-chat" disabled={busy} onClick={()=>change()}>{t.create}</button>
      <h2><Icon name="history"/>{t.history}</h2>
      <div className="chat-history">{items.map(item=><div key={item.id} className={'history-row'+(active===item.id?' selected':'')}>
        <button disabled={busy} aria-current={active===item.id?'true':undefined} onClick={()=>select(item.id)}>{item.title || t.untitled}</button>
        <button disabled={busy} aria-label={t.remove+' '+(item.title||t.untitled)} onClick={()=>change(item.id)}><Icon name="trash-2"/></button>
      </div>)}</div>
      {error && <p role="alert">{t.error} <button onClick={load}>{t.retry}</button></p>}
    </aside>
    {active!==null ? <Conversation key={active} id={active} language={language}
      onTitle={title=>setItems(list=>list.map(c=>c.id===active?{...c,title}:c))}/> :
      <div className="empty-chat">{!busy && t.empty}</div>}
  </div>
}

function Conversation({id,language,onTitle}:Props & {id:number,onTitle:(title:string)=>void}) {
  const t=studyCopy[language]
  const [messages,setMessages]=useState<Message[]>([])
  const [draft,setDraft]=useState('')
  const [partial,setPartial]=useState('')
  const [question,setQuestion]=useState('')
  const [ready,setReady]=useState(false)
  const [error,setError]=useState(false)
  const [attempt,retry]=useState(0)
  const lifetime=useRef<AbortController>()
  const scroller=useRef<HTMLDivElement>(null)
  const follow=useRef(true)
  const {reading,play}=useReading(language,()=>setError(true))
  useEffect(()=>{
    const controller=new AbortController()
    lifetime.current=controller
    setReady(false)
    chats.history(id,controller.signal).then(data=>{
      if(controller.signal.aborted) return
      setMessages(data);setReady(true);setError(false)
    }).catch(()=>{if(!controller.signal.aborted) setError(true)})
    return ()=>controller.abort()
  },[id,attempt])
  useLayoutEffect(()=>{
    if(scroller.current && follow.current) scroller.current.scrollTop=scroller.current.scrollHeight
  },[messages,partial,question])
  async function submit(event:FormEvent) {
    event.preventDefault()
    const text=draft.trim()
    if(!text || question || !ready || !lifetime.current) return
    const signal=lifetime.current.signal
    if(document.activeElement instanceof HTMLInputElement) document.activeElement.blur()
    setDraft('');setQuestion(text);setPartial('');setError(false);follow.current=true
    let answer=''
    try {
      const title=await streamReply(id,text,language,signal,part=>{answer+=part;setPartial(answer)})
      if(signal.aborted) return
      onTitle(title)
      setMessages(list=>[...list,{role:'user',content:text},{role:'assistant',content:answer}])
    } catch {
      if(!signal.aborted) {setDraft(text);setError(true);setReady(false)}
    } finally {if(!signal.aborted) {setQuestion('');setPartial('')}}
  }
  const rows:Message[]=question ? [...messages,{role:'user',content:question},{role:'assistant',content:partial}] : messages
  return <section className="conversation"><div className="transcript" ref={scroller}
    onScroll={e=>{const el=e.currentTarget;follow.current=el.scrollHeight-el.scrollTop-el.clientHeight<64}}>
    {rows.map((m,i)=>m.role==='user' ? <div key={i} className="question">{m.content}</div> :
      <article key={i} className="answer"><div className="speaker">SP ONE
        <button disabled={!m.content || i>=messages.length} aria-pressed={reading===i} aria-label={reading===i?t.stop:t.read}
          onClick={()=>play(i,m.content)}><Icon name="volume-2"/>{reading===i && t.stop}</button></div>
        <div className="answer-body"><MathText text={m.content || '…'}/></div></article>)}
    </div>
    {error && <div role="alert">{t.error} {!ready && <button onClick={()=>retry(v=>v+1)}>{t.retry}</button>}</div>}
    <div className="compose-row">
      <form onSubmit={submit}><input aria-label={t.ask} placeholder={t.ask} value={draft} maxLength={16000}
        disabled={!ready || !!question} inputMode="none" onChange={e=>setDraft(e.target.value)}/>
        <button aria-label={t.send} disabled={!ready || !!question || !draft.trim()} onMouseDown={e=>e.preventDefault()}><Icon name="arrow-right"/></button>
      </form>
      <HoldButton language={language} disabled={!ready || !!question} onText={setDraft} onError={()=>setError(true)}/>
    </div></section>
}
