import { type ReactNode, useCallback, useState } from 'react'

import { getLesson } from './api'
import { Board } from './Board'
import { whoseTurn } from './explore'
import { FindTheMove } from './FindTheMove'
import type { Look } from './looks'
import { Page } from './Page'
import { useAnswer } from './useAnswer'

interface Props {
  id: string
  open: boolean
  look: Look
  onLeave: () => void
  /** The button that goes to the other kinds of practice. */
  children: ReactNode
}

/** First the idea on a few boards, where I sometimes play the move. Then I use it in puzzles. */
export function OneLesson({ id, open, look, onLeave, children }: Props) {
  const { answer: lesson, noServer, askAgain } = useAnswer(
    useCallback(() => getLesson(id), [id]),
    open,
  )
  const [at, setAt] = useState(0)
  const [misses, setMisses] = useState(0)

  const goTo = (card: number) => {
    setAt(card)
    setMisses(0)
  }

  if (!lesson) {
    return (
      <Page
        title={noServer ? 'Can’t reach your server.' : 'Getting the lesson.'}
        detail={noServer ? 'Is Tailscale on?' : ''}
        actions={noServer && <button onClick={askAgain}>Try again</button>}
      >
        <div />
      </Page>
    )
  }

  const { cards } = lesson
  if (at === cards.length) {
    return (
      <FindTheMove open={open} look={look} lesson={lesson}>
        {children}
      </FindTheMove>
    )
  }

  const { title, words, position, last_move, arrows, find, hint } = cards[at]
  // The next card shows the move I had to find, or what they do after it.
  const onMove = (move: string) => (move === find ? goTo(at + 1) : setMisses(misses + 1))
  const isLast = at === cards.length - 1

  return (
    <Page
      title={misses ? 'Not that one. Try again.' : title}
      detail={misses ? hint : words}
      actions={
        <>
          <span>
            {at + 1} of {cards.length}
          </span>
          <div className="buttons">
            <button
              className="quiet"
              data-key="ArrowLeft"
              onClick={() => (at === 0 ? onLeave() : goTo(at - 1))}
            >
              Back
            </button>
            <button
              className={find ? 'quiet' : undefined}
              data-key="ArrowRight"
              onClick={() => goTo(at + 1)}
            >
              {find ? 'Show me' : isLast ? 'Your turn' : 'Next'}
            </button>
          </div>
        </>
      }
    >
      <Board
        position={position}
        mySide={whoseTurn(cards[0].position)}
        lastMove={last_move}
        arrows={arrows}
        canMove={find !== null}
        resets={misses}
        onMove={onMove}
      />
    </Page>
  )
}
