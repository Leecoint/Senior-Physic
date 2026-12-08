import type { ReactNode } from 'react'
import { Icon } from './Icon'

export function PageHeader({home,title,children,left}:{home:string,title:string,children?:ReactNode,left?:ReactNode}) {
  return <header className="nav">{left ?? <a href="#/home"><Icon name="chevron-left"/>{home}</a>}
    <h1>{title}</h1><div className="nav-actions">{children}</div></header>
}
