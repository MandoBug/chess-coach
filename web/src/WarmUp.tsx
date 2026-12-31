import { type ReactNode, useState } from 'react'

import { FindTheMove } from './FindTheMove'
import type { Look } from './looks'
import { Page } from './Page'

const PUZZLES = 3

/** What a puzzle has to know when it's a part of my warm-up. */
export interface WarmUpPart {
  /** How many parts I did before this one. */
  at: number
  total: number
  isLast: boolean
  onNext: () => void
}

interface Props {
  open: boolean
  look: Look
  /** The button that goes to the other kinds of practice. */
  children: ReactNode
}

/** A few easy ones right before a game. It goes on if I miss one, because it's not a test. */
export function WarmUp({ open, look, children }: Props) {
  const [at, setAt] = useState(0)

  if (at === PUZZLES) {
    return (
      <Page
        title="You’re warmed up. Go play."
        detail="Before each move, look at every check, and at what they can take."
        actions={
          <div className="buttons">
            {children}
            <button onClick={() => window.open('https://www.chess.com/play/online')}>
              Chess.com
            </button>
          </div>
        }
      >
        <div />
      </Page>
    )
  }

  const part = {
    at,
    total: PUZZLES,
    isLast: at === PUZZLES - 1,
    onNext: () => setAt(at + 1),
  }
  return (
    <FindTheMove open={open} look={look} warmUp={part}>
      {children}
    </FindTheMove>
  )
}
