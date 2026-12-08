import { useEffect, useRef, useState } from 'react'
import { getDocument, GlobalWorkerOptions, PDFDocumentProxy, RenderTask } from 'pdfjs-dist/legacy/build/pdf'
import workerUrl from 'pdfjs-dist/legacy/build/pdf.worker.min.js?url'
import type { ResourceLabels } from '../i18n/resources'
import { useFrame, Zoom } from './PreviewTools'

GlobalWorkerOptions.workerSrc=workerUrl

export default function PdfPreview({url,t}:{url:string,t:ResourceLabels}) {
  const [pdf,setPdf]=useState<PDFDocumentProxy|null>(null)
  const [page,setPage]=useState(1)
  const [zoom,setZoom]=useState(1)
  const [error,setError]=useState(false)
  const canvas=useRef<HTMLCanvasElement>(null)
  const {frame,width,height}=useFrame()
  useEffect(()=>{
    let active=true
    const task=getDocument({url,isEvalSupported:false,enableXfa:false})
    task.promise.then(doc=>{if(active) setPdf(doc)}).catch(()=>{if(active) setError(true)})
    return ()=>{active=false;void task.destroy()}
  },[url])
  useEffect(()=>{
    if(!pdf || !canvas.current || !width || !height) return
    let active=true
    let rendering:RenderTask|undefined
    const surface=canvas.current
    async function draw(doc:PDFDocumentProxy) {
      const sheet=await doc.getPage(page)
      if(!active) return
      const base=sheet.getViewport({scale:1})
      const scale=Math.min(width/base.width,height/base.height)*zoom
      const ratio=Math.min(window.devicePixelRatio||1,2)
      const viewport=sheet.getViewport({scale:scale*ratio})
      surface.width=Math.floor(viewport.width)
      surface.height=Math.floor(viewport.height)
      surface.style.width=Math.floor(base.width*scale)+'px'
      surface.style.height=Math.floor(base.height*scale)+'px'
      rendering=sheet.render({canvasContext:surface.getContext('2d')!,viewport})
      await rendering.promise
    }
    draw(pdf).catch(()=>{if(active) setError(true)})
    return ()=>{active=false;rendering?.cancel()}
  },[pdf,page,zoom,width,height])
  return <>
    <div ref={frame} className="preview-frame"><div className="sheet-center">
      {error?<p role="alert">{t.error}</p>:<canvas ref={canvas} aria-label={t.pdf+' '+page}/>}
    </div></div>
    <div className="preview-tools">
      <button disabled={!pdf || page<=1} aria-label={t.previous} onClick={()=>setPage(n=>n-1)}>‹</button>
      <output>{pdf?page+' / '+pdf.numPages:t.loading}</output>
      <button disabled={!pdf || page>=pdf.numPages} aria-label={t.next} onClick={()=>setPage(n=>n+1)}>›</button>
      <Zoom t={t} zoom={zoom} setZoom={setZoom}/>
    </div></>
}
