import type { Language } from '../i18n'

export type Chat = {id:number, title:string}
export type Message = {role:'assistant'|'user', content:string}
const base = '/api/study'
async function checked(path:string, options?:RequestInit) {
  const response = await fetch(base+path, options)
  if (!response.ok) throw new Error('Study HTTP '+response.status)
  return response
}
function post(data:unknown):RequestInit {
  return {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}
}
export const chats = {
  list: async ():Promise<Chat[]> => (await checked('/chats')).json(),
  create: async ():Promise<Chat> => (await checked('/chats',{method:'POST'})).json(),
  remove: (id:number) => checked('/chats/'+id,{method:'DELETE'}),
  history: async (id:number,signal:AbortSignal):Promise<Message[]> =>
    (await checked('/chats/'+id,{signal})).json(),
}
export async function streamReply(id:number,text:string,language:Language,signal:AbortSignal,append:(part:string)=>void) {
  const response = await checked('/chats/'+id+'/reply',{...post({text,language}),signal})
  if (!response.body) throw Error('Missing stream')
  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let pending = ''
  try {
    while (true) {
      const {done,value} = await reader.read()
      pending += decoder.decode(value,{stream:!done})
      const lines = pending.split('\n')
      pending = lines.pop()!
      for (const line of lines) {
        const event = JSON.parse(line)
        if (event.done && typeof event.title === 'string') return event.title as string
        if (typeof event.delta !== 'string') throw Error('Incomplete reply')
        append(event.delta)
      }
      if (done) throw Error('Missing final event')
    }
  } finally { reader.releaseLock() }
}
export const voice = {
  async speak(text:string,language:Language) {
    return (await checked('/voice/speak',post({text,language}))).json()
  },
  async transcribe(language:Language) {
    const response = await checked('/voice/transcribe?language='+language, {
      method:'POST',body:new Blob(['sp-one-mock-audio'],{type:'application/octet-stream'}),
    })
    return (await response.json()).text as string
  },
}
