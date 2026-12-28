import type { ReactNode } from 'react'

/** More letters than this get a little smaller, so they still fit on a phone. */
const ROOM_FOR_WORDS = 105

interface Props {
  title: string
  detail: string
  /** The big thing: the board, or my numbers. */
  children?: ReactNode
  actions?: ReactNode
}

/** What every page has next to the picture: a few words, one big thing and the buttons. */
export function Page({ title, detail, children, actions }: Props) {
  return (
    <>
      <div className="words" aria-live="polite">
        <h1>{title}</h1>
        <p className={detail.length > ROOM_FOR_WORDS ? 'long' : ''}>{detail}</p>
      </div>

      {children && <div className="board-space">{children}</div>}

      <div className="actions">{actions}</div>
    </>
  )
}
