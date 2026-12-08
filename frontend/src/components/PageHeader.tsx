import type { ReactNode } from 'react'
import { Icon } from './Icon'

export function PageHeader({home,title,children}:{home:string,title:string,children?:ReactNode}) {
  return <header className="nav"><a href="#/home"><Icon name="chevron-left"/>{home}</a>
    <h1>{title}</h1><div className="nav-actions">{children}</div></header>
}
