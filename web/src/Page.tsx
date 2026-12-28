import type { ReactNode } from 'react'

import { currentLook } from './looks'

const PAGES = [
  { address: '#', name: 'Fix bugs' },
  { address: '#games', name: 'My games' },
  { address: '#stats', name: 'Stats' },
]

/** More letters than this get a little smaller, so they still fit on a phone. */
const ROOM_FOR_WORDS = 105

interface Props {
  /** The address of this page. */
  here: string
  title: string
  detail: string
  /** The big thing: the board, or my numbers. */
  children?: ReactNode
  actions?: ReactNode
}

/** What every page has: the picture, a few words, one big thing and the buttons. */
export function Page({ here, title, detail, children, actions }: Props) {
  const { className, Picture } = currentLook

  return (
    <main className={`page ${className}`}>
      <nav>
        {PAGES.map(({ address, name }) => (
          <a key={address} href={address} aria-current={address === here ? 'page' : undefined}>
            {name}
          </a>
        ))}
      </nav>

      <div className="picture">
        <Picture />
      </div>

      <div className="words" aria-live="polite">
        <h1>{title}</h1>
        <p className={detail.length > ROOM_FOR_WORDS ? 'long' : ''}>{detail}</p>
      </div>

      {children && <div className="board-space">{children}</div>}

      <div className="actions">{actions}</div>
    </main>
  )
}
