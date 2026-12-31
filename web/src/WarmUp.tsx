import { type ReactNode, useEffect, useState } from 'react'

import { type Bug, getFixedBug } from './api'
import { FindTheMove } from './FindTheMove'
import { FixBugs } from './FixBugs'
import type { Look } from './looks'
import { Page } from './Page'
import { SpotTheDanger } from './SpotTheDanger'

// First a few easy puzzles, then one board where something is in danger, then a bug I fixed.
const PUZZLES = 3
const DANGER = PUZZLES
const BUG = PUZZLES + 1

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
  const bug = useFixedBug()
  const total = bug ? BUG + 1 : BUG
  const part = { at, total, onNext: () => setAt(at + 1) }

  if (at === total) {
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

  // The danger board and the bug get ready behind the puzzles, so they're there when I need them.
  return (
    <>
      <div className="content" hidden={at >= DANGER}>
        <FindTheMove open={open && at < DANGER} look={look} warmUp={part}>
          {children}
        </FindTheMove>
      </div>
      <div className="content" hidden={at !== DANGER}>
        <SpotTheDanger open={open} look={look} warmUp={part}>
          {children}
        </SpotTheDanger>
      </div>
      {bug && (
        <div className="content" hidden={at !== BUG}>
          <FixBugs open={open} look={look} wantedBug={bug} warmUp={part} />
        </div>
      )}
    </>
  )
}

/** Ask for one only once, so it never changes while I'm warming up. Without one, I just skip it. */
function useFixedBug() {
  const [bug, setBug] = useState<Bug | null>(null)
  useEffect(() => {
    getFixedBug()
      .then(({ bug }) => setBug(bug))
      .catch(() => {})
  }, [])
  return bug
}
