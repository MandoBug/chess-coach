import type { ReactNode } from 'react'

/** More letters than this get a little smaller, so they still fit on a phone. */
const LONG = 105
const VERY_LONG = 145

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
        <p className={sizeFor(detail)}>{detail}</p>
      </div>

      {children && <div className="board-space">{children}</div>}

      <div className="actions">{actions}</div>
    </>
  )
}

function sizeFor({ length }: string) {
  if (length > VERY_LONG) return 'very long'
  return length > LONG ? 'long' : ''
}
