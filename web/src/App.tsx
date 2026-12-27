import { useCallback, useEffect, useState } from 'react'

import { getNextBug, type NextBug, showMe, tryMove } from './api'
import { Board } from './Board'
import { positionAfter, whoseTurn } from './explore'
import { currentLook } from './looks'
import { type Step, whatToSay } from './messages'

/** One screen, one question: what should I fix? */
export function App() {
  const { className, Picture, Progress, progressWords } = currentLook
  const [next, setNext] = useState<NextBug | null>(null)
  const [step, setStep] = useState<Step>({ name: 'loading' })
  const [resets, setResets] = useState(0)
  const bug = next?.bug ?? null
  const needsBoard = bug !== null || step.name === 'loading'

  // The old bug stays on the board until the new one is here, so the pieces slide across.
  const loadNextBug = useCallback(async () => {
    try {
      const answer = await getNextBug()
      setNext(answer)
      setResets((count) => count + 1)
      setStep(
        answer.bug
          ? { name: 'my turn', canShowMe: answer.bug.can_show_me }
          : { name: 'nothing to fix', processing: answer.games_processing },
      )
    } catch {
      setStep({ name: 'no server' })
    }
  }, [])

  useEffect(() => {
    void loadNextBug()
  }, [loadNextBug])

  const onMove = useCallback(
    async (move: string) => {
      if (!bug) return
      if (step.name === 'exploring') {
        setStep({ name: 'exploring', moves: [...step.moves, move] })
        return
      }
      setStep({ name: 'checking' })
      try {
        const answer = await tryMove(bug, move)
        if (answer.good) {
          setStep({ name: 'solved', move, answer })
        } else {
          setResets((count) => count + 1)
          setStep({ name: 'wrong', canShowMe: answer.can_show_me })
        }
      } catch {
        setStep({ name: 'no server' })
      }
    },
    [bug, step],
  )

  const lookAtAnswer = async () => {
    if (!bug) return
    try {
      const { good_moves } = await showMe(bug)
      setStep({ name: 'shown', goodMoves: good_moves })
    } catch {
      setStep({ name: 'no server' })
    }
  }

  const explore = (moves: string[] = []) => setStep({ name: 'exploring', moves })

  const { title, detail } = whatToSay(step, bug)
  const moves = movesPlayed(step)
  const done = step.name === 'solved' || step.name === 'shown'
  const solved = step.name === 'solved' ? step.answer.times_solved : (bug?.times_solved ?? 0)

  return (
    <main className={`page ${className}`}>
      <div className="picture">
        <Picture />
      </div>

      <div className="words" aria-live="polite">
        <h1>{title}</h1>
        <p>{detail}</p>
      </div>

      {needsBoard && (
        <div className="board-space">
          {bug && (
            <Board
              position={positionAfter(bug.position, moves)}
              mySide={whoseTurn(bug.position)}
              lastMove={moves.at(-1) ?? bug.their_move}
              arrow={bestMove(step)}
              canMove={['my turn', 'wrong', 'exploring'].includes(step.name)}
              resets={resets}
              onMove={onMove}
            />
          )}
        </div>
      )}

      <div className="actions">
        {bug && step.name !== 'exploring' && (
          <div className="progress">
            <Progress solved={solved} total={bug.times_to_fix} />
            {!done && <span>{progressWords(solved, bug.times_to_fix)}</span>}
          </div>
        )}
        {done && (
          <div className="buttons">
            <button className="quiet" onClick={() => explore()}>
              Explore
            </button>
            <button onClick={loadNextBug}>Next bug</button>
          </div>
        )}
        {step.name === 'exploring' && (
          <div className="buttons">
            <button className="quiet" disabled={!moves.length} onClick={() => explore(moves.slice(0, -1))}>
              Undo
            </button>
            <button className="quiet" disabled={!moves.length} onClick={() => explore()}>
              Reset
            </button>
            <button onClick={loadNextBug}>Next bug</button>
          </div>
        )}
        {(step.name === 'my turn' || step.name === 'wrong') && step.canShowMe && (
          <button onClick={lookAtAnswer}>Show me</button>
        )}
        {step.name === 'no server' && <button onClick={loadNextBug}>Try again</button>}
      </div>
    </main>
  )
}

/** Every move on the board since the bug started. */
function movesPlayed(step: Step): string[] {
  if (step.name === 'solved') return [step.move]
  if (step.name === 'exploring') return step.moves
  return []
}

/** Point at the best move, but only once I found a good one or asked to see it. */
function bestMove(step: Step): string | null {
  if (step.name === 'shown') return step.goodMoves[0]
  if (step.name === 'solved' && !step.answer.best) return step.answer.good_moves![0]
  return null
}
