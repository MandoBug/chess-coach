import { useCallback, useEffect, useEffectEvent, useState } from 'react'

import { getNextPuzzle, type Puzzle, showPuzzle, tryPuzzle } from './api'
import { Board } from './Board'
import { positionAfter, whoseTurn } from './explore'
import type { Look } from './looks'
import { Page } from './Page'
import { type PuzzleStep, puzzleInWords } from './puzzleWords'

/** How long I get to see my own move before they answer. */
const THEY_THINK = 550

/** Puzzles other people got from real games, near my level. */
export function Puzzles({ open, look }: { open: boolean; look: Look }) {
  const { Progress } = look
  const [puzzle, setPuzzle] = useState<Puzzle | null>(null)
  const [step, setStep] = useState<PuzzleStep>({ name: 'loading' })
  // Everything played so far: their first move, then mine, then theirs, and so on.
  const [moves, setMoves] = useState<string[]>([])
  const [level, setLevel] = useState(0)
  const [resets, setResets] = useState(0)

  const loadNextPuzzle = useCallback(async () => {
    try {
      const { puzzle } = await getNextPuzzle()
      setPuzzle(puzzle)
      setMoves([])
      setLevel(puzzle?.level ?? 0)
      setResets((count) => count + 1)
      setStep(puzzle ? { name: 'their turn', reply: puzzle.their_move } : { name: 'no puzzles' })
    } catch {
      setStep({ name: 'no server', tryAgain: loadNextPuzzle })
    }
  }, [])

  // Get one when the page opens, but never swap one I'm still working on.
  const onOpen = useEffectEvent(() => {
    if (step.name === 'no server') step.tryAgain()
    else if (!puzzle) void loadNextPuzzle()
  })
  useEffect(() => {
    if (open) onOpen()
  }, [open])

  // Play their next move, or the rest of the answer if I asked for it.
  const next = nextToPlay(step, moves)
  useEffect(() => {
    if (!next || !open) return
    const timer = setTimeout(() => {
      setMoves((moves) => [...moves, next])
      setStep((step) => (step.name === 'their turn' ? { name: 'my turn' } : step))
    }, THEY_THINK)
    return () => clearTimeout(timer)
  }, [next, open])

  const onMove = useCallback(
    async (move: string) => {
      if (!puzzle) return
      setStep({ name: 'checking' })
      try {
        const answer = await tryPuzzle(puzzle, [...onlyMine(moves), move])
        setLevel(answer.level)
        if (!answer.good) {
          setResets((count) => count + 1)
          setStep({ name: 'wrong' })
          return
        }
        setMoves([...moves, move])
        setStep(answer.done ? { name: 'solved', answer } : { name: 'their turn', reply: answer.reply! })
      } catch {
        setStep({ name: 'no server', tryAgain: () => onMove(move) })
      }
    },
    [puzzle, moves],
  )

  const lookAtAnswer = async () => {
    if (!puzzle) return
    try {
      const { moves: line, themes } = await showPuzzle(puzzle)
      setStep({ name: 'shown', line, themes })
    } catch {
      setStep({ name: 'no server', tryAgain: lookAtAnswer })
    }
  }

  const { title, detail } = puzzleInWords(step, puzzle, moves)

  return (
    <Page
      title={title}
      detail={detail}
      actions={
        <>
          {puzzle && (
            <div className="progress">
              <Progress solved={countFound(step, puzzle, moves)} total={puzzle.moves_to_find} />
              <span>Level {level}</span>
            </div>
          )}
          {step.name === 'wrong' && <button onClick={lookAtAnswer}>Show me</button>}
          {(step.name === 'solved' || step.name === 'shown') && (
            <button onClick={loadNextPuzzle}>Next puzzle</button>
          )}
          {step.name === 'no server' && <button onClick={step.tryAgain}>Try again</button>}
          {step.name === 'no puzzles' && <button onClick={loadNextPuzzle}>Try again</button>}
        </>
      }
    >
      {/* Hold the board's place while it loads, so nothing jumps. */}
      {puzzle ? (
        <Board
          position={positionAfter(puzzle.position, moves)}
          mySide={whoseTurn(positionAfter(puzzle.position, [puzzle.their_move]))}
          lastMove={moves.at(-1) ?? null}
          arrow={null}
          canMove={step.name === 'my turn' || step.name === 'wrong'}
          resets={resets}
          onMove={onMove}
        />
      ) : (
        step.name === 'loading' && <div />
      )}
    </Page>
  )
}

const onlyMine = (moves: string[]) => moves.filter((_, i) => i % 2 === 1)

/** How many of the moves I found myself. */
function countFound(step: PuzzleStep, puzzle: Puzzle, moves: string[]) {
  if (step.name === 'shown') return 0
  // A different checkmate can end it early, and that still counts as all of them.
  if (step.name === 'solved') return puzzle.moves_to_find
  return onlyMine(moves).length
}

/** The move that plays by itself now, if there is one. */
function nextToPlay(step: PuzzleStep, moves: string[]) {
  if (step.name === 'their turn') return step.reply
  if (step.name === 'shown') return step.line[moves.length]
  return undefined
}
