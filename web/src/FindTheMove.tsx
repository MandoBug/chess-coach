import { type ReactNode, useCallback, useEffect, useEffectEvent, useState } from 'react'

import { getNextPuzzle, type Lesson, type Puzzle, showPuzzle, tryPuzzle } from './api'
import { Board } from './Board'
import { CardButtons, ExploreButtons } from './DoneButtons'
import { positionAfter } from './explore'
import type { Look } from './looks'
import { Page } from './Page'
import { mySide, type PuzzleStep, puzzleInWords } from './puzzleWords'
import type { WarmUpPart } from './WarmUp'

/** How long I get to see my own move before they answer. */
const THEY_THINK = 550

interface Props {
  open: boolean
  look: Look
  /** Only puzzles for this lesson. Without one, it's anything near my level. */
  lesson?: Lesson
  /** Easy ones, as a part of my warm-up. */
  warmUp?: WarmUpPart
  /** The button that goes to the other kinds of practice. */
  children?: ReactNode
}

/** Puzzles other people got from real games. */
export function FindTheMove({ open, look, lesson, warmUp, children }: Props) {
  const { Progress } = look
  const [puzzle, setPuzzle] = useState<Puzzle | null>(null)
  const [step, setStep] = useState<PuzzleStep>({ name: 'loading' })
  // Everything played so far: their first move, then mine, then theirs, and so on.
  const [moves, setMoves] = useState<string[]>([])
  const [level, setLevel] = useState(0)
  const [found, setFound] = useState(lesson?.found ?? 0)
  const [resets, setResets] = useState(0)
  const lessonId = warmUp ? 'warm-up' : lesson?.id

  const loadNextPuzzle = useCallback(async () => {
    try {
      const { puzzle } = await getNextPuzzle(lessonId)
      setPuzzle(puzzle)
      setMoves([])
      setLevel(puzzle?.level ?? 0)
      setResets((count) => count + 1)
      setStep(puzzle ? { name: 'their turn', reply: puzzle.their_move } : { name: 'no puzzles' })
    } catch {
      setStep({ name: 'no server', tryAgain: loadNextPuzzle })
    }
  }, [lessonId])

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
      // Moving a piece once I'm done is just playing around.
      if (step.name === 'cards') {
        setStep({ name: 'exploring', line: movesOnBoard(step, moves), extra: [move] })
        return
      }
      if (step.name === 'exploring') {
        setStep({ ...step, extra: [...step.extra, move] })
        return
      }
      setStep({ name: 'checking' })
      try {
        const answer = await tryPuzzle(puzzle, [...onlyMine(moves), move], lessonId)
        setLevel(answer.level)
        if (answer.found !== null) setFound(answer.found)
        if (!answer.good) {
          setResets((count) => count + 1)
          setStep({ name: 'wrong', problem: answer.problem })
          return
        }
        const line = [...moves, move]
        setMoves(line)
        setStep(
          answer.done
            ? { name: 'solved', answer, line, why: answer.why! }
            : { name: 'their turn', reply: answer.reply! },
        )
      } catch {
        setStep({ name: 'no server', tryAgain: () => onMove(move) })
      }
    },
    [puzzle, moves, step, lessonId],
  )

  const lookAtAnswer = async () => {
    if (!puzzle) return
    try {
      const { moves: line, themes, why } = await showPuzzle(puzzle)
      setStep({ name: 'shown', line, themes, why })
    } catch {
      setStep({ name: 'no server', tryAgain: lookAtAnswer })
    }
  }

  // After the last part of a warm-up this gets one puzzle too many, and I never see it.
  const goOn = () => {
    warmUp?.onNext()
    void loadNextPuzzle()
  }

  const { title, detail } = puzzleInWords(step, puzzle, moves, lesson, Boolean(warmUp))
  const done = step.name === 'solved' || step.name === 'shown'
  const onBoard = movesOnBoard(step, moves)
  const showCard = (at: number) => setStep(cardOrExplore(step, at))
  const nextPuzzle = <button onClick={goOn}>{warmUp ? 'Next' : 'Next puzzle'}</button>
  // In a lesson or a warm-up, it shows how far I am in the whole thing.
  const whole = lesson
    ? { solved: Math.min(found, lesson.to_find), total: lesson.to_find }
    : warmUp && { solved: warmUp.at, total: warmUp.total }

  return (
    <Page
      title={title}
      detail={detail}
      actions={
        <>
          {puzzle && !whole && step.name !== 'cards' && step.name !== 'exploring' && (
            <div className="progress">
              <Progress solved={countFound(step, puzzle, moves)} total={puzzle.moves_to_find} />
              {!done && <span>Level {level}</span>}
            </div>
          )}
          {/* Once I'm done, the words say it instead. Five of these don't fit next to two buttons. */}
          {puzzle && whole && !done && step.name !== 'cards' && step.name !== 'exploring' && (
            <div className="progress">
              <Progress {...whole} />
            </div>
          )}
          {/* Only before I start, so I never leave in the middle of one by accident. */}
          {moves.length < 2 && (step.name === 'their turn' || step.name === 'my turn') && children}
          {step.name === 'no puzzles' && children}
          {step.name === 'wrong' && <button onClick={lookAtAnswer}>Show me</button>}
          {done && (
            <div className="buttons">
              <button className="quiet" onClick={() => showCard(0)}>
                See why
              </button>
              {nextPuzzle}
            </div>
          )}
          {step.name === 'cards' && (
            <CardButtons at={step.at} count={step.why.length} onShow={showCard}>
              {nextPuzzle}
            </CardButtons>
          )}
          {step.name === 'exploring' && (
            <ExploreButtons moves={step.extra} onChange={(extra) => setStep({ ...step, extra })}>
              {nextPuzzle}
            </ExploreButtons>
          )}
          {step.name === 'no server' && <button onClick={step.tryAgain}>Try again</button>}
          {step.name === 'no puzzles' && !warmUp && (
            <button onClick={loadNextPuzzle}>Try again</button>
          )}
          {step.name === 'no puzzles' && warmUp && nextPuzzle}
        </>
      }
    >
      {/* Hold the board's place while it loads, so nothing jumps. */}
      {puzzle ? (
        <Board
          position={positionAfter(puzzle.position, onBoard)}
          mySide={mySide(puzzle)}
          lastMove={onBoard.at(-1) ?? null}
          arrows={step.name === 'cards' ? step.why[step.at].arrows : []}
          canMove={['my turn', 'wrong', 'cards', 'exploring'].includes(step.name)}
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

/** A card shows the board right after that move of mine. */
function movesOnBoard(step: PuzzleStep, moves: string[]) {
  if (step.name === 'cards') return step.line.slice(0, 2 * step.at + 2)
  if (step.name === 'exploring') return [...step.line, ...step.extra]
  return moves
}

/** Show a card, or let me play on from the end if there are no more. */
function cardOrExplore(step: PuzzleStep, at: number): PuzzleStep {
  if (!('why' in step)) return step
  const { line, why } = step
  return at < why.length ? { name: 'cards', line, why, at } : { name: 'exploring', line, extra: [] }
}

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
