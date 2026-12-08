export type Point=[number,number]
export type Stroke={tool:'pen'|'erase',points:Point[]}
export type Task={key:string,text:string,done:boolean}
export type Summary={id:number,title:string,updated_at:string}
export type Note=Summary & {revision:number,body:string,tasks:Task[],strokes:Stroke[]}
export type Content=Pick<Note,'title'|'body'|'tasks'|'strokes'>
export type SaveStatus='saved'|'saving'|'failed'|'conflict'

async function request(path:string,method='GET',data?:unknown,keepalive=false) {
  const response=await fetch('/api/notes'+path,{method,keepalive,
    headers:data?{'Content-Type':'application/json'}:undefined,body:data?JSON.stringify(data):undefined})
  if(!response.ok) throw new Error(String(response.status))
  return response
}
export const notes={
  list:async():Promise<Summary[]> => (await request('')).json(),
  get:async(id:number):Promise<Note> => (await request('/'+id)).json(),
  create:async(title:string):Promise<Note> => (await request('','POST',{title})).json(),
  remove:(id:number)=>request('/'+id,'DELETE'),
}

// One queue per open note. An acknowledgement advances the revision without replacing newer edits.
export class Editor {
  note: Note
  status:SaveStatus='saved'
  notify=()=>{}
  private dirty=false
  private timer=0
  private running:Promise<boolean>|null=null
  private get key(){return 'todo.draft.'+this.note.id}
  constructor(note:Note){
    this.note=note
    const saved=sessionStorage.getItem(this.key)
    if(saved){
      const recovered=JSON.parse(saved) as Note
      if(recovered.id===note.id){this.note=recovered;this.dirty=true;this.status='saving'}
    }
  }
  edit(change:Partial<Content>){
    this.note={...this.note,...change}
    this.dirty=true
    this.status='saving'
    this.notify()
    clearTimeout(this.timer)
    this.timer=window.setTimeout(()=>void this.flush(),350)
  }
  remember(){
    if(!this.dirty)return true
    try{
      sessionStorage.setItem(this.key,JSON.stringify(this.note))
      return true
    }catch{return false}
  }
  flush(keepalive=false):Promise<boolean>{
    clearTimeout(this.timer)
    if(this.running) return this.running
    if(!this.dirty) return Promise.resolve(true)
    this.running=this.write(keepalive).finally(()=>{this.running=null})
    return this.running
  }
  private async write(keepalive:boolean){
    this.status='saving'
    this.notify()
    try{
      while(this.dirty){
        const sent=this.note
        const response=await request('/'+sent.id,'PUT',sent,keepalive)
        const ack=await response.json()
        this.dirty=this.note!==sent
        this.note={...this.note,revision:ack.revision,updated_at:ack.updated_at}
      }
      this.status='saved'
      sessionStorage.removeItem(this.key)
      return true
    }catch(e){
      this.status=e instanceof Error && e.message==='409'?'conflict':'failed'
      this.remember()
      return false
    }finally{this.notify()}
  }
  discardBackup(){clearTimeout(this.timer);this.dirty=false;sessionStorage.removeItem(this.key)}
}
