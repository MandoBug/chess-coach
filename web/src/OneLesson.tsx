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

/** First the idea on a few boards, and then I use it in puzzles. */
export function OneLesson({ id, open, look, onLeave, children }: Props) {
  const { answer: lesson, noServer, askAgain } = useAnswer(
    useCallback(() => getLesson(id), [id]),
    open,
  )
  const [at, setAt] = useState(0)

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

  const { title, words, position, last_move, arrows } = cards[at]
  return (
    <Page
      title={title}
      detail={words}
      actions={
        <>
          <span>
            {at + 1} of {cards.length}
          </span>
          <div className="buttons">
            <button
              className="quiet"
              data-key="ArrowLeft"
              onClick={() => (at === 0 ? onLeave() : setAt(at - 1))}
            >
              Back
            </button>
            <button data-key="ArrowRight" onClick={() => setAt(at + 1)}>
              {at < cards.length - 1 ? 'Next' : 'Your turn'}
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
        canMove={false}
        resets={0}
      />
    </Page>
  )
}
