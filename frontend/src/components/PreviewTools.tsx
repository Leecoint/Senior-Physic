import { useLayoutEffect, useRef, useState } from 'react'
import type { ResourceLabels } from '../i18n/resources'

export function useFrame() {
  const frame=useRef<HTMLDivElement>(null)
  const [size,setSize]=useState({width:0,height:0})
  useLayoutEffect(()=>{
    const element=frame.current!
    function measure(){setSize({width:element.clientWidth,height:element.clientHeight})}
    measure()
    const observer=new ResizeObserver(measure)
    observer.observe(element)
    return ()=>observer.disconnect()
  },[])
  return {frame,...size}
}
export function Zoom({t,zoom,setZoom}:{t:ResourceLabels,zoom:number,setZoom:(value:number)=>void}) {
  return <>
    <button aria-label={t.smaller} disabled={zoom<=0.5} onClick={()=>setZoom(zoom-.25)}>−</button>
    <output>{Math.round(100*zoom)}%</output>
    <button aria-label={t.larger} disabled={zoom>=3} onClick={()=>setZoom(zoom+.25)}>+</button>
    <button onClick={()=>setZoom(1)}>{t.fit}</button>
  </>
}
