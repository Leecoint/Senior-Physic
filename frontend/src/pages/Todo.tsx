import { MutableRefObject,useCallback,useEffect,useLayoutEffect,useReducer,useRef,useState } from 'react'
import { PageHeader } from '../components/PageHeader'
import { Icon } from '../components/Icon'
import { NoteCanvas,Tool } from '../components/NoteCanvas'
import { copy,Language } from '../i18n'
import { todoCopy } from '../i18n/todo'
import { Editor,notes,Note,Summary,Task,Stroke } from '../services/notes'
import '../styles/todo.css'

export type LeaveGuard=MutableRefObject<null|(()=>Promise<boolean>)>
type Props={language:Language,guard:LeaveGuard}

export function Todo({language,guard}:Props){
  const t=todoCopy[language],common=copy[language]
  const [editor,setEditor]=useState<Editor|null>(null)
  const [items,setItems]=useState<Summary[]>([])
  const [error,setError]=useState(false),[busy,setBusy]=useState(true)
  const [attempt,retry]=useState(0)
  const alive=useRef(true)
  function open(note:Note){
    localStorage.setItem('todo.current',String(note.id))
    setEditor(new Editor(note))
  }
  useEffect(()=>{
    let live=true;alive.current=true
    async function start(){
      setBusy(true)
      try{
        const list=await notes.list()
        const id=Number(localStorage.getItem('todo.current'))
        const item=list.find(n=>n.id===id)??list[0]
        const detail=item?await notes.get(item.id):null
        if(live){setItems(list);if(detail)open(detail);setError(false)}
      }catch{if(live)setError(true)}
      finally{if(live)setBusy(false)}
    }
    void start()
    return ()=>{live=false;alive.current=false}
  },[attempt])
  async function manage(action:()=>Promise<void>){
    if(busy)return
    setBusy(true);setError(false)
    try{await action()}catch{if(alive.current)setError(true)}
    finally{if(alive.current)setBusy(false)}
  }
  async function showList(){
    if(!editor)return
    const list=await notes.list()
    if(!(await editor.flush()) || !alive.current)return
    setItems(list.map(item=>item.id===editor.note.id?editor.note:item))
    setEditor(null)
  }
  async function remove(item:Summary){
    if(!window.confirm(t.confirm))return
    await notes.remove(item.id)
    sessionStorage.removeItem('todo.draft.'+item.id)
    setItems(list=>list.filter(n=>n.id!==item.id))
  }
  if(editor)return <Workspace key={editor.note.id} editor={editor} language={language} guard={guard}
    onList={()=>void manage(showList)} busy={busy} listError={error}
    reload={()=>manage(async()=>{
      const server=await notes.get(editor.note.id)
      editor.discardBackup();open(server)
    })}/>
  return <main className="subpage screen notes-screen"><PageHeader home={common.home} title={common.todo}>
    <button disabled={busy} onClick={()=>manage(async()=>{const n=await notes.create(t.untitled);if(alive.current)open(n)})}>+ {t.newNote}</button>
    </PageHeader>
    <h2>{t.notes}</h2>
    {error && <p role="alert">{t.loadError} <button onClick={()=>retry(v=>v+1)}>{t.retry}</button></p>}
    <div className="notes-list">{items.map(item=><div key={item.id}>
      <button disabled={busy} onClick={()=>manage(async()=>{const n=await notes.get(item.id);if(alive.current)open(n)})}>{item.title||t.untitled}</button>
      <button disabled={busy} aria-label={t.remove+' '+(item.title||t.untitled)} onClick={()=>manage(()=>remove(item))}><Icon name="trash-2"/></button>
    </div>)}</div>{!busy && !items.length && !error && <p>{t.empty}</p>}
  </main>
}

type WorkspaceProps=Props & {editor:Editor,onList:()=>void,busy:boolean,listError:boolean,reload:()=>void}
function Workspace({editor,language,guard,onList,busy,listError,reload}:WorkspaceProps){
  const t=todoCopy[language],common=copy[language]
  const [,refresh]=useReducer(n=>n+1,0)
  const [tool,setTool]=useState<Tool>('pen')
  const history=useRef<Stroke[][]>([])
  const [removed,setRemoved]=useState<{task:Task,position:number}|null>(null)
  const body=useRef<HTMLTextAreaElement>(null)
  const focusTask=useRef<string|null>(null)
  const note=editor.note
  useLayoutEffect(()=>{
    history.current=[];setRemoved(null)
    editor.notify=refresh
    guard.current=()=>editor.flush()
    void editor.flush()
    const leave=()=>{editor.remember();void editor.flush(true)}
    const unloading=(event:BeforeUnloadEvent)=>{
      if(!editor.remember()){event.preventDefault();event.returnValue=''}
      void editor.flush(true)
    }
    window.addEventListener('beforeunload',unloading)
    const hidden=()=>{if(document.visibilityState==='hidden')leave()}
    window.addEventListener('pagehide',leave)
    document.addEventListener('visibilitychange',hidden)
    return ()=>{
      editor.notify=()=>{};guard.current=null
      window.removeEventListener('beforeunload',unloading)
      window.removeEventListener('pagehide',leave);document.removeEventListener('visibilitychange',hidden)
      leave()
    }
  },[editor,guard])
  useLayoutEffect(()=>{
    if(focusTask.current){
      document.getElementById('item-'+focusTask.current)?.focus();focusTask.current=null
    }
  },[note.tasks])
  const date=new Date(note.updated_at.replace(' ','T')+'Z').toLocaleDateString(language==='en'?'en-US':language,
    {month:'long',day:'numeric'})
  const changeCanvas=useCallback((next:Stroke[])=>{
    history.current=[...history.current.slice(-49),editor.note.strokes]
    editor.edit({strokes:next})
  },[editor])
  function editTask(key:string,patch:Partial<Task>){
    editor.edit({tasks:note.tasks.map(task=>task.key===key?{...task,...patch}:task)})
  }
  function add(){
    const key=Array.from(crypto.getRandomValues(new Uint32Array(4)),v=>v.toString(16).padStart(8,'0')).join('')
    focusTask.current=key
    editor.edit({tasks:[...note.tasks,{key,text:'',done:false}]})
  }
  function remove(task:Task,index:number){
    setRemoved({task,position:index});editor.edit({tasks:note.tasks.filter(row=>row.key!==task.key)})
  }
  function restore(){
    if(!removed)return
    const tasks=note.tasks.slice();tasks.splice(removed.position,0,removed.task)
    editor.edit({tasks});setRemoved(null)
  }
  function mode(value:Tool){
    if(value==='text')body.current?.focus({preventScroll:true})
    else if(document.activeElement instanceof HTMLElement)document.activeElement.blur()
    setTool(value)
  }
  return <main className="subpage screen todo-screen">
    <PageHeader home={common.home} title={common.todo} left={<button className="notes-back" disabled={busy}
      onMouseDown={e=>e.preventDefault()} onClick={onList}><Icon name="chevron-left"/>{t.notes}</button>}>
      <span role="status" className="save-state">{t[editor.status]}</span>
      {(editor.status==='failed'||editor.status==='conflict') && <button onClick={()=>editor.flush()}>{t.retry}</button>}
      {editor.status==='conflict' && <button onClick={()=>{if(window.confirm(t.discard))reload()}}>{t.reload}</button>}
    </PageHeader>
    {listError && <p role="alert">{t.loadError} <button onClick={onList}>{t.retry}</button></p>}
    <div className="note-work"><section className="note-writing">
      <input className="plan-title" aria-label={t.title} placeholder={t.untitled} maxLength={256} value={note.title}
        onFocus={()=>setTool('text')} onChange={e=>editor.edit({title:e.target.value})}/>
      <time>{date}</time>
      <div className="task-list">{note.tasks.map((task,index)=><div className="task-row" data-done={task.done} key={task.key}>
        <label className="task-check"><input type="checkbox" aria-label={t.done+' '+(index+1)} checked={task.done}
          onChange={e=>editTask(task.key,{done:e.target.checked})}/></label>
        <input id={'item-'+task.key} className="task-text" aria-label={t.task+' '+(index+1)} value={task.text}
          maxLength={2048} placeholder={t.task} onFocus={()=>setTool('text')} onChange={e=>editTask(task.key,{text:e.target.value})}/>
        <button aria-label={t.remove+' '+t.task+' '+(index+1)} onMouseDown={e=>e.preventDefault()} onClick={()=>remove(task,index)}><Icon name="trash-2"/></button>
      </div>)}</div>
      <div className="task-actions"><button onClick={add}>+ {t.add}</button>
        {removed && <span role="status">{t.removed} <button onClick={restore}>{t.restore}</button></span>}</div>
      <textarea aria-label={t.body} placeholder={t.bodyHint} ref={body} maxLength={100000} value={note.body}
        onFocus={()=>setTool('text')} onChange={e=>editor.edit({body:e.target.value})}/>
    </section><NoteCanvas strokes={note.strokes} tool={tool} label={t.drawing}
      commit={stroke=>changeCanvas([...editor.note.strokes,stroke])}/></div>
    <footer className="note-tools">
      {(['text','pen','erase'] as const).map((v,i)=><button key={v} aria-pressed={tool===v}
        onMouseDown={e=>e.preventDefault()} onClick={()=>mode(v)}><Icon name={['type','pencil','eraser'][i]}/>{t[v]}</button>)}
      <button disabled={!history.current.length} onClick={()=>{
        const strokes=history.current.pop();if(strokes)editor.edit({strokes})
      }}><Icon name="undo-2"/>{t.undo}</button>
      <button className="minor clear" disabled={!note.strokes.length} onClick={()=>changeCanvas([])}>{t.clear}</button>
      <a className="minor" href="#/home">{common.home}</a>
    </footer></main>
}
