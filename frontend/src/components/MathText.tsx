import { Fragment, memo } from 'react'
import katex from 'katex'
import 'katex/dist/katex.min.css'

// Only KaTeX output reaches the HTML sink. All other input stays a React text node.
export const MathText = memo(function MathText({text}:{text:string}) {
  const tokens = /\\\(([\s\S]*?)\\\)|\\\[([\s\S]*?)\\\]|\$\$([\s\S]*?)\$\$|(?<![\\$])\$(?!\$)((?:\\.|[^$\n\\])+?)\$(?!\$)/g
  const parts = []
  let cursor = 0
  let match
  while ((match=tokens.exec(text)) !== null) {
    parts.push(text.slice(cursor,match.index))
    const [,inline,block,dollars,single] = match
    try {
      const html = katex.renderToString(inline ?? block ?? dollars ?? single,{
        displayMode:block !== undefined || dollars !== undefined,
        trust:false,throwOnError:true,maxExpand:500,maxSize:20,strict:'ignore',
      })
      parts.push(<span key={match.index} dangerouslySetInnerHTML={{__html:html}}/>)
    } catch { parts.push(<Fragment key={match.index}>{match[0]}</Fragment>) }
    cursor = tokens.lastIndex
  }
  return <>{parts}{text.slice(cursor)}</>
})
