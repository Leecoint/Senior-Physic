import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { candidates } from '../i18n/pinyin'
import { copy, Language } from '../i18n'
import { Icon } from './Icon'

type Field = HTMLInputElement | HTMLTextAreaElement
function editable(node:EventTarget | null): node is Field {
  return (node instanceof HTMLTextAreaElement ||
    (node instanceof HTMLInputElement && ['text','search','url','tel','email','password'].includes(node.type)))
    && !node.disabled && !node.readOnly
}
function insert(field:Field, text:string, back=false) {
  const value = field.value
  let start = field.selectionStart ?? value.length
  const end = field.selectionEnd ?? value.length
  if (back && start === end) start -= Array.from(value.slice(0,start)).pop()?.length ?? 0
  if (field.maxLength >= 0 && value.length - end + start + text.length > field.maxLength) return
  const prototype = field instanceof HTMLInputElement ? HTMLInputElement.prototype : HTMLTextAreaElement.prototype
  Object.getOwnPropertyDescriptor(prototype,'value')!.set!.call(field,value.slice(0,start)+text+value.slice(end))
  if (field.selectionStart !== null) field.setSelectionRange(start+text.length,start+text.length)
  field.dispatchEvent(new Event('input',{bubbles:true}))
}
export function Keyboard({language}: {language:Language}) {
  const t = copy[language]
  const [field,setField] = useState<Field|null>(null)
  const [preview,setPreview] = useState('')
  const [zh,setZh] = useState(language==='zh-CN')
  const [shift,setShift] = useState(false)
  const [symbols,setSymbols] = useState(false)
  const [buffer,setBuffer] = useState('')
  const [page,setPage] = useState(0)
  const root = useRef<HTMLDivElement>(null)
  const options = candidates(buffer)
  function compose(text:string) { setBuffer(text); setPage(0) }
  function hide() { field?.blur(); setField(null); compose('') }
  useEffect(()=>setZh(language==='zh-CN'),[language])
  useEffect(()=>{
    function read(event:Event) {
      if (editable(event.target)) {
        setPreview(event.target.type==='password' ? '•'.repeat(event.target.value.length) : event.target.value)
      }
    }
    function focus(event:FocusEvent) {
      if (editable(event.target)) {
        event.target.inputMode='none'
        setField(event.target); read(event); compose(''); setShift(false); setSymbols(false)
      } else if (!root.current?.contains(event.target as Node)) setField(null)
    }
    function blur(event:FocusEvent) {
      if (editable(event.target) && !root.current?.contains(event.relatedTarget as Node)) setField(null)
    }
    document.addEventListener('focusin',focus)
    document.addEventListener('focusout',blur)
    document.addEventListener('input',read)
    return () => {
      document.removeEventListener('focusin',focus); document.removeEventListener('focusout',blur)
      document.removeEventListener('input',read)
    }
  },[])
  useEffect(()=>{
    if (!field) return
    function key(event:KeyboardEvent) {
      if (event.key==='Escape') { event.stopImmediatePropagation(); hide() }
      else if (event.key!=='Shift') compose('')
    }
    document.addEventListener('keydown',key,true)
    return ()=>document.removeEventListener('keydown',key,true)
  },[field])
  useLayoutEffect(()=>{
    const node=root.current
    if(!field || !node) return
    const measure=()=>{
      document.documentElement.style.setProperty('--keyboard-height',node.offsetHeight+'px')
      field.scrollIntoView({block:'nearest',inline:'nearest'})
    }
    measure()
    const observer=new ResizeObserver(measure)
    observer.observe(node)
    return ()=>{observer.disconnect();document.documentElement.style.removeProperty('--keyboard-height')}
  },[field])
  if (!field || !field.isConnected) return null
  function commit(text:string) { insert(field!,text); compose('') }
  function type(char:string) {
    if (zh && !symbols && !shift) compose(buffer+char)
    else { commit(char); setShift(false) }
  }
  function enter() {
    if (buffer) commit(options[page*5] || buffer)
    else if (field instanceof HTMLTextAreaElement) insert(field,'\n')
    else { const form = field?.form; hide(); form?.requestSubmit() }
  }
  const rows = symbols ? ['1234567890','+-=*/()[]','.,?!:;@_%'] : ['qwertyuiop','asdfghjkl','zxcvbnm']
  return <div className="keyboard" ref={root} role="group" aria-label={t.keyboard}
    onMouseDown={e=>e.preventDefault()}>
    <div className="key-top"><output aria-label={t.input}>{preview || ' '}</output>
      <button onClick={hide}>{t.hide}</button></div>
    {zh && !symbols && <div className="candidates"><span>{buffer}</span>
      {options.slice(page*5,page*5+5).map(word=><button key={word} onClick={()=>commit(word)}>{word}</button>)}
      <button aria-label={t.previous} disabled={!page} onClick={()=>setPage(page-1)}>‹</button>
      <button aria-label={t.next} disabled={(page+1)*5>=options.length} onClick={()=>setPage(page+1)}>›</button>
    </div>}
    {rows.map(row=><div className="keys" key={row}>{Array.from(shift?row.toUpperCase():row).map(ch=>
      <button key={ch} onClick={()=>type(ch)}>{ch}</button>)}</div>)}
    <div className="keys functions">
      <button aria-label={t.shift} aria-pressed={shift} onClick={()=>{compose('');setShift(!shift)}}>⇧</button>
      <button onClick={()=>{compose('');setSymbols(!symbols)}}>{symbols?t.letters:t.symbols}</button>
      <button aria-pressed={zh} onClick={()=>{compose('');setZh(!zh);setSymbols(false);setShift(false)}}>中 / EN</button>
      <button className="space" onClick={()=>commit(buffer ? options[page*5] || buffer : ' ')}>{t.space}</button>
      <button aria-label={t.backspace} onClick={()=>buffer ? compose(buffer.slice(0,-1)) : insert(field,'',true)}><Icon name="delete"/></button>
      <button onClick={enter}>{t.enter}</button>
    </div>
  </div>
}
