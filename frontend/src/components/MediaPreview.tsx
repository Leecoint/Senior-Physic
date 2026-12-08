import { lazy, Suspense, useEffect, useRef, useState } from 'react'
import type { ResourceLabels } from '../i18n/resources'
import { Item, library } from '../services/resources'
import { Icon } from './Icon'
import { useFrame, Zoom } from './PreviewTools'

const PdfPreview=lazy(()=>import('./PdfPreview'))
type Props={url:string,t:ResourceLabels}
function Picture({url,t,title}:Props & {title:string}) {
  const {frame,width,height}=useFrame()
  const [natural,setNatural]=useState({w:1,h:1})
  const [zoom,setZoom]=useState(1)
  const [failed,setFailed]=useState(false)
  const scale=Math.min(width/natural.w,height/natural.h)*zoom
  return <><div className="preview-frame" ref={frame}><div className="sheet-center">
    {failed?<p role="alert">{t.error}</p>:<img alt={title} src={url} style={{width:natural.w*scale,height:natural.h*scale}}
      onError={()=>setFailed(true)} onLoad={e=>setNatural({w:e.currentTarget.naturalWidth,h:e.currentTarget.naturalHeight})}/>}
  </div></div><div className="preview-tools"><Zoom t={t} zoom={zoom} setZoom={setZoom}/></div></>
}

function stamp(seconds:number) {
  const n=Number.isFinite(seconds)?Math.floor(seconds):0
  return Math.floor(n/60)+':'+String(n%60).padStart(2,'0')
}
function Player({url,t,video,volume}:Props & {video:boolean,volume:number}) {
  const player=useRef<HTMLMediaElement|null>(null)
  const wrapper=useRef<HTMLDivElement>(null)
  const [duration,setDuration]=useState(0)
  const [time,setTime]=useState(0)
  const [playing,setPlaying]=useState(false)
  const [level,setLevel]=useState(volume)
  const [failed,setFailed]=useState(false)
  const [full,setFull]=useState(false)
  useEffect(()=>{
    const changed=()=>setFull(document.fullscreenElement===wrapper.current)
    document.addEventListener('fullscreenchange',changed)
    return ()=>document.removeEventListener('fullscreenchange',changed)
  },[])
  useEffect(()=>{if(player.current) player.current.volume=level/100},[level])
  const events={
    src:url,preload:'metadata',onLoadedMetadata:()=>setDuration(player.current!.duration),
    onTimeUpdate:()=>setTime(player.current!.currentTime),onPlay:()=>setPlaying(true),
    onPause:()=>setPlaying(false),onEnded:()=>setPlaying(false),onError:()=>setFailed(true),
  }
  async function toggle(){
    try { if(player.current?.paused) await player.current.play(); else player.current?.pause() }
    catch {setFailed(true)}
  }
  return <div className="media-player" ref={wrapper}>
    <div className="playback-stage">{video?<video ref={el=>{player.current=el}} playsInline {...events}/>:
      <><Icon name="music"/><audio ref={el=>{player.current=el}} {...events}/></>}
      {failed && <p role="alert">{t.error}</p>}</div>
    <div className="preview-tools player-tools">
      <button onClick={toggle} disabled={!duration}>{playing?t.pause:t.play}</button>
      <output>{stamp(time)} / {stamp(duration)}</output>
      <input type="range" className="timeline" aria-label={t.seek} min="0" max={duration||0} step="0.01" value={time}
        onChange={e=>{const n=Number(e.target.value);player.current!.currentTime=n;setTime(n)}}/>
      <label>{t.volume} <input type="range" aria-label={t.volume} min="0" max="100" value={level}
        onChange={e=>setLevel(Number(e.target.value))}/></label>
      {video && <button onClick={async()=>{try{if(full) await document.exitFullscreen();else await wrapper.current?.requestFullscreen()}catch{setFailed(true)}}}>{full?t.exit:t.full}</button>}
    </div></div>
}

export function MediaPreview({item,title,t,close,volume}:{item:Item,title:string,t:ResourceLabels,close:()=>void,volume:number}){
  const url=library.file(item.id)
  return <section className="resource-preview" aria-label={title}>
    <header><h2>{title}</h2><button onClick={close} autoFocus>{t.close} ×</button></header>
    {item.kind==='pdf'?<Suspense fallback={<p>{t.loading}</p>}><PdfPreview url={url} t={t}/></Suspense>:
      item.kind==='image'?<Picture url={url} t={t} title={title}/>:<Player url={url} t={t} volume={volume} video={item.kind==='video'}/>}
  </section>
}
