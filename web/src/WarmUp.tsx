import { type ReactNode, useState } from 'react'

import { FindTheMove } from './FindTheMove'
import type { Look } from './looks'
import { Page } from './Page'
import { SpotTheDanger } from './SpotTheDanger'

// First a few easy puzzles, and then one board where something is in danger.
const PUZZLES = 3
const TOTAL = PUZZLES + 1

/** What a puzzle or a board has to know when it's a part of my warm-up. */
export interface WarmUpPart {
  /** How many parts I did before this one. */
  at: number
  total: number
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
  const part = { at, total: TOTAL, onNext: () => setAt(at + 1) }

  if (at === TOTAL) {
    return (
      <div className="content">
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
      </div>
    )
  }

  // The board gets ready behind the puzzles, so it's there when I need it.
  return (
    <>
      <div className="content" hidden={at >= PUZZLES}>
        <FindTheMove open={open && at < PUZZLES} look={look} warmUp={part}>
          {children}
        </FindTheMove>
      </div>
      <div className="content" hidden={at < PUZZLES}>
        <SpotTheDanger open={open} look={look} warmUp={part}>
          {children}
        </SpotTheDanger>
      </div>
    </>
  )
}
