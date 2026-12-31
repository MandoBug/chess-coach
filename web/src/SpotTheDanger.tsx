import { type ReactNode, useCallback, useEffect, useEffectEvent, useState } from 'react'

import { type DangerBoard, getDangerBoard, showDanger, tapPiece } from './api'
import { Board } from './Board'
import { dangerInWords, type DangerStep } from './dangerWords'
import { hasPiece } from './explore'
import type { Look } from './looks'
import { Page } from './Page'
import type { WarmUpPart } from './WarmUp'

interface Props {
  open: boolean
  look: Look
  /** Only one board, as a part of my warm-up. */
  warmUp?: WarmUpPart
  /** The button that goes to the other kinds of practice. */
  children?: ReactNode
}

/** Everything I know about the squares I tapped: 'found' or 'fine'. */
type Marks = Record<string, 'found' | 'fine'>

/** No best move to find here. Just look at the whole board, and tap what can be taken for free. */
export function SpotTheDanger({ open, look, warmUp, children }: Props) {
  const { Progress } = look
  const [board, setBoard] = useState<DangerBoard | null>(null)
  const [step, setStep] = useState<DangerStep>({ name: 'loading' })
  const [marks, setMarks] = useState<Marks>({})
  const [arrows, setArrows] = useState<string[]>([])

  const count = (mark: 'found' | 'fine') => Object.values(marks).filter((is) => is === mark).length
  const found = count('found')
  const wrong = count('fine')
  const done = step.name === 'shown' || (board !== null && found === board.to_find)

  const loadNextBoard = useCallback(async () => {
    try {
      const { board } = await getDangerBoard()
      setBoard(board)
      setMarks({})
      setArrows([])
      setStep(board ? { name: 'my turn' } : { name: 'no boards' })
    } catch {
      setStep({ name: 'no server', tryAgain: loadNextBoard })
    }
  }, [])

  // Get one when I open this, but never swap one I'm still looking at.
  const onOpen = useEffectEvent(() => {
    if (step.name === 'no server') step.tryAgain()
    else if (!board) void loadNextBoard()
  })
  useEffect(() => {
    if (open) onOpen()
  }, [open])

  const onTap = useCallback(
    async (square: string) => {
      if (!board || done || square in marks || !hasPiece(board.position, square)) return
      try {
        const { counts, good, reason, arrows } = await tapPiece(board, square)
        if (!counts) {
          setStep({ name: 'does not count' })
          return
        }
        setMarks((marks) => ({ ...marks, [square]: good ? 'found' : 'fine' }))
        setArrows(arrows)
        setStep(good ? { name: 'found', reason: reason! } : { name: 'not that one', reason: reason! })
      } catch {
        setStep({ name: 'no server', tryAgain: () => onTap(square) })
      }
    },
    [board, done, marks],
  )

  const lookAtAnswer = async () => {
    if (!board) return
    try {
      const { pieces } = await showDanger(board)
      setMarks(Object.fromEntries(pieces.map(({ square }) => [square, 'found'])))
      setArrows(pieces.flatMap(({ arrows }) => arrows))
      setStep({ name: 'shown', reason: pieces.length === 1 ? pieces[0].reason : null })
    } catch {
      setStep({ name: 'no server', tryAgain: lookAtAnswer })
    }
  }

  const { title, detail } = dangerInWords(step, board, found, wrong)
  const onBoard = { solved: step.name === 'shown' ? 0 : found, total: board?.to_find ?? 0 }
  const nothingYet = step.name === 'my turn' || step.name === 'loading'

  return (
    <Page
      title={title}
      detail={detail}
      actions={
        <>
          {board && (
            <div className="progress">
              <Progress {...(warmUp ? { solved: warmUp.at, total: warmUp.total } : onBoard)} />
            </div>
          )}
          <div className="buttons">
            {nothingYet && children}
            {done && !warmUp && <button onClick={loadNextBoard}>Next board</button>}
            {warmUp && (done || step.name === 'no boards') && (
              <button onClick={warmUp.onNext}>Next</button>
            )}
            {!done && wrong > 0 && <button onClick={lookAtAnswer}>Show me</button>}
            {step.name === 'no server' && <button onClick={step.tryAgain}>Try again</button>}
          </div>
        </>
      }
    >
      {/* Hold the board's place while it loads, so nothing jumps. */}
      {board ? (
        <Board
          position={board.position}
          mySide={board.me === 'white' ? 'w' : 'b'}
          lastMove={board.last_move}
          arrows={arrows}
          marks={marks}
          canMove={false}
          resets={0}
          onTap={onTap}
        />
      ) : (
        step.name === 'loading' && <div />
      )}
    </Page>
  )
}
