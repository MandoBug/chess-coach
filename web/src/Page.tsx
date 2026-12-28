import type { ReactNode } from 'react'

import { currentLook } from './looks'

interface Props {
  title: string
  detail: string
  /** The way to the other page. */
  link: { to: string; words: string }
  /** The big thing: the board, or my numbers. */
  children?: ReactNode
  actions?: ReactNode
}

/** What every page has: the picture, a few words, one big thing and the buttons. */
export function Page({ title, detail, link, children, actions }: Props) {
  const { className, Picture } = currentLook

  return (
    <main className={`page ${className}`}>
      <a className="other-page" href={link.to}>
        {link.words}
      </a>

      <div className="picture">
        <Picture />
      </div>

      <div className="words" aria-live="polite">
        <h1>{title}</h1>
        <p>{detail}</p>
      </div>

      {children && <div className="board-space">{children}</div>}

      <div className="actions">{actions}</div>
    </main>
  )
}
