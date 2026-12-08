import { PointerEvent as ReactPointerEvent,useLayoutEffect,useRef,useState } from 'react'
import type { Point, Stroke } from '../services/notes'
export type Tool='text'|'pen'|'erase'
type Props={strokes:Stroke[],tool:Tool,label:string,commit:(stroke:Stroke)=>void}
const WIDTH=700,HEIGHT=500

function paint(ctx:CanvasRenderingContext2D,stroke:Stroke){
  ctx.globalCompositeOperation=stroke.tool==='erase'?'destination-out':'source-over'
  ctx.lineWidth=stroke.tool==='erase'?26:4
  ctx.strokeStyle=ctx.fillStyle='#fff'
  ctx.lineCap=ctx.lineJoin='round'
  const [start,...rest]=stroke.points
  if(!rest.length){
    ctx.beginPath();ctx.arc(start[0]*WIDTH,start[1]*HEIGHT,ctx.lineWidth/2,0,Math.PI*2);ctx.fill();return
  }
  ctx.beginPath();ctx.moveTo(start[0]*WIDTH,start[1]*HEIGHT)
  for(const [x,y] of rest)ctx.lineTo(x*WIDTH,y*HEIGHT)
  ctx.stroke()
}

export function NoteCanvas({strokes,tool,label,commit}:Props){
  const host=useRef<HTMLDivElement>(null),canvas=useRef<HTMLCanvasElement>(null)
  const [size,setSize]=useState(1)
  const active=useRef<{id:number,stroke:Stroke}|null>(null)
  useLayoutEffect(()=>{
    const bounds=host.current!
    const resize=()=>setSize(Math.min(bounds.clientWidth/WIDTH,bounds.clientHeight/HEIGHT))
    resize()
    const watcher=new ResizeObserver(resize);watcher.observe(bounds)
    return ()=>watcher.disconnect()
  },[])
  function redraw(){
    const surface=canvas.current!,ctx=surface.getContext('2d')!
    ctx.setTransform(surface.width/WIDTH,0,0,surface.height/HEIGHT,0,0)
    ctx.clearRect(0,0,WIDTH,HEIGHT)
    for(const stroke of strokes)paint(ctx,stroke)
    if(active.current)paint(ctx,active.current.stroke)
  }
  useLayoutEffect(()=>{redraw()},[size,strokes])
  function point(e:ReactPointerEvent<HTMLCanvasElement>):Point{
    const rect=e.currentTarget.getBoundingClientRect()
    const unit=(n:number)=>Math.round(Math.max(0,Math.min(n,1))*10000)/10000
    return [unit((e.clientX-rect.left)/rect.width),unit((e.clientY-rect.top)/rect.height)]
  }
  function extend(e:ReactPointerEvent<HTMLCanvasElement>){
    const gesture=active.current
    if(gesture?.id!==e.pointerId)return
    const next=point(e),points=gesture.stroke.points,last=points[points.length-1]
    if(next[0]!==last[0]||next[1]!==last[1])points.push(next)
  }
  const ratio=window.devicePixelRatio||1
  return <div ref={host} className="drawing-area"><canvas aria-label={label} ref={canvas}
    width={Math.max(1,Math.round(WIDTH*size*ratio))} height={Math.max(1,Math.round(HEIGHT*size*ratio))}
    style={{width:WIDTH*size,height:HEIGHT*size}} data-tool={tool}
    onPointerDown={e=>{
      if(tool==='text'||e.button!==0||active.current)return
      e.currentTarget.setPointerCapture(e.pointerId)
      const stroke={tool,points:[point(e)]}
      active.current={id:e.pointerId,stroke}
      paint(e.currentTarget.getContext('2d')!,stroke)
    }} onPointerMove={e=>{
      const gesture=active.current
      if(gesture?.id!==e.pointerId)return
      const points=gesture.stroke.points,last=points[points.length-1]
      extend(e)
      paint(e.currentTarget.getContext('2d')!,{tool:gesture.stroke.tool,points:[last,points[points.length-1]]})
    }}
    onPointerUp={e=>{
      if(active.current?.id!==e.pointerId)return
      extend(e);const stroke=active.current.stroke;active.current=null;commit(stroke)
    }} onLostPointerCapture={()=>{if(active.current){active.current=null;redraw()}}}
  /></div>
}
