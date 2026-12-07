import { useEffect, useRef, useState, PointerEvent } from 'react'
import type { Language } from '../i18n'
import { studyCopy } from '../i18n/study'
import { voice } from '../services/study'
import { Icon } from './Icon'

export function useReading(language:Language,onError:()=>void) {
  const [reading,setReading] = useState<number|null>(null)
  const token = useRef(0)
  const timer = useRef(0)
  function stop() {
    token.current++
    clearTimeout(timer.current)
    window.speechSynthesis?.cancel()
    setReading(null)
  }
  useEffect(()=>stop,[language])
  async function play(index:number,text:string) {
    stop()
    if (index===reading) return
    const request = token.current
    setReading(index)
    try {
      const result = await voice.speak(text,language)
      if (request!==token.current) return
      const finish = () => { if(request===token.current) stop() }
      const synth = window.speechSynthesis
      const local = synth?.getVoices().find(v=>v.localService && v.lang.startsWith(language.slice(0,2)))
      if (local) {
        const utterance = new SpeechSynthesisUtterance(result.text)
        utterance.voice=local
        utterance.onend=finish
        utterance.onerror=()=>{if(request===token.current) timer.current=window.setTimeout(finish,1200)}
        synth.speak(utterance)
      } else { timer.current=window.setTimeout(finish,Math.min(8000,1500+text.length*55)) }
    } catch { if(request===token.current) {stop();onError()} }
  }
  return {reading,play}
}

type HoldProps = {language:Language, disabled:boolean, onText:(text:string)=>void, onError:()=>void}
export function HoldButton({language,disabled,onText,onError}:HoldProps) {
  const t = studyCopy[language]
  const [status,setStatus] = useState<'idle'|'release'|'outside'|'working'|'cancelled'>('idle')
  const pointer = useRef<number|null>(null)
  const live = useRef(true)
  const timer = useRef(0)
  useEffect(()=>{live.current=true;return ()=>{live.current=false;clearTimeout(timer.current)}},[])
  function inside(e:PointerEvent<HTMLButtonElement>) {
    const box=e.currentTarget.getBoundingClientRect()
    return e.clientX>=box.left && e.clientX<=box.right && e.clientY>=box.top && e.clientY<=box.bottom
  }
  function cancel() {
    pointer.current=null
    setStatus('cancelled')
    timer.current=window.setTimeout(()=>setStatus('idle'),1000)
  }
  async function finish(e:PointerEvent<HTMLButtonElement>) {
    if(e.pointerId!==pointer.current) return
    if(!inside(e)) {cancel();return}
    pointer.current=null
    setStatus('working')
    try {
      const text=await voice.transcribe(language)
      if(live.current) onText(text)
    } catch {if(live.current) onError()}
    finally {if(live.current) setStatus('idle')}
  }
  return <div className="hold-wrap">
    {status!=='idle' && <span className="hold-hint" role="status">{t[status]}</span>}
    <button className="hold" disabled={disabled || status==='working'}
      data-held={status==='release' || status==='outside'}
      onContextMenu={e=>e.preventDefault()}
      onPointerDown={e=>{
        if(e.button!==0 || pointer.current!==null) return
        clearTimeout(timer.current)
        e.currentTarget.setPointerCapture(e.pointerId)
        pointer.current=e.pointerId
        setStatus('release')
      }}
      onPointerMove={e=>{if(e.pointerId===pointer.current) setStatus(inside(e)?'release':'outside')}}
      onLostPointerCapture={()=>{if(pointer.current!==null) cancel()}}
      onPointerCancel={()=>{if(pointer.current!==null) cancel()}}
      onPointerUp={finish}><Icon name="mic"/>{t.talk}</button>
  </div>
}
