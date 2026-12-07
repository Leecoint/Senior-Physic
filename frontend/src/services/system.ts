import { useCallback, useEffect, useRef, useState } from 'react'
import type { Language } from '../i18n'

const defaults = { language: 'en' as Language, wifi: true, bluetooth: true, battery: 100,
  volume: 65, brightness: 100, network: null as string | null, paired_device: null as string | null }
export type Settings = typeof defaults
type Key = Exclude<keyof Settings, 'battery'>
export type Update = <K extends Key>(key: K, value: Settings[K]) => void

export function useSystem() {
  const [settings, set] = useState(defaults)
  const [ready, setReady] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState(false)
  const pending = useRef(new Map<Key, Settings[Key]>())
  const busy = useRef(false)
  const restore = useCallback(async () => {
    try {
      const response = await fetch('/api/system', {cache:'no-store'})
      if (!response.ok) throw Error()
      set(await response.json())
      setReady(true)
      setError(false)
    } catch { setError(true) }
  }, [])
  useEffect(() => { void restore() }, [restore])

  async function flush() {
    if (busy.current) return
    busy.current = true
    setSaving(true)
    try {
      while (pending.current.size) {
        const [key, value] = pending.current.entries().next().value!
        const response = await fetch('/api/system/' + key, {
          method:'PATCH', headers:{'Content-Type':'application/json'}, body: JSON.stringify({value}),
        })
        if (!response.ok) throw Error()
        if (pending.current.get(key) === value) pending.current.delete(key)
      }
      setError(false)
    } catch { setError(true) }
    finally { busy.current = false; setSaving(false) }
  }
  const update: Update = (key, value) => {
    set(current => ({...current, [key]: value}))
    pending.current.set(key, value)
    void flush()
  }
  return { settings, ready, saving, error, update, retry: ready ? flush : restore }
}
