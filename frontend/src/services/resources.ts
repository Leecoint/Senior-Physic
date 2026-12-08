export type Kind = 'pdf'|'image'|'video'|'audio'
export interface Collection {id:number;title:string;zh:string}
export interface Item extends Collection {group:number|null; downloaded:boolean;kind:Kind}
export interface Catalog {collections:Collection[];items:Item[]}
async function request<T>(path:string, options?:RequestInit):Promise<T> {
  const response = await fetch('/api/resources'+path,options)
  if(!response.ok) throw new Error('Resources HTTP '+response.status)
  return response.json()
}
export const library = {
  catalog:()=>request<Catalog>(''),
  offline:(id:number,downloaded:boolean)=>request<{downloaded:boolean}>('/'+id+'/offline',{
    method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({downloaded}),
  }),
  join:(invitation:string)=>request<{status:'unavailable'|'joined'}>('/groups/join',{
    method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({invitation}),
  }),
  file:(id:number)=>'/api/resources/'+id+'/file',
}
