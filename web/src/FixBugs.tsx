import { useCallback, useEffect, useEffectEvent, useState } from 'react'

import { type Bug, getBug, getNextBug, type NextBug, showMe, tryMove } from './api'
import { Board } from './Board'
import { makeCards } from './cards'
import { CardButtons, ExploreButtons } from './DoneButtons'
import { positionAfter, whoseTurn } from './explore'
import type { Look, LookWords } from './looks'
import { type Step, whatToSay } from './messages'
import { Page } from './Page'
import type { WarmUpPart } from './WarmUp'

interface Props {
  open: boolean
  look: Look
  /** Ask the server again how many bugs are fixed, so the picture can change. */
  countFixed?: () => void
  /** A bug I picked from the review of a game, or the one for my warm-up. That one goes first. */
  wantedBug: { id: number } | null
  /** Only this one bug, as a part of my warm-up. */
  warmUp?: WarmUpPart
}

/** One bug at a time: what should I have played? */
export function FixBugs({ open, look, countFixed, wantedBug, warmUp }: Props) {
  const { Progress, words } = look
  const [next, setNext] = useState<NextBug | null>(null)
  const [step, setStep] = useState<Step>({ name: 'loading' })
  const [resets, setResets] = useState(0)
  const bug = next?.bug ?? null

  // The old bug stays on the board until the new one is here, so the pieces slide across.
  const load = useCallback(async (ask: () => Promise<NextBug>) => {
    try {
      const answer = await ask()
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
  const loadNextBug = useCallback(() => load(getNextBug), [load])
  const tryAgain = () => (wantedBug && !bug ? load(() => getBug(wantedBug.id)) : loadNextBug())

  useEffect(() => {
    if (wantedBug) void load(() => getBug(wantedBug.id))
  }, [wantedBug, load])

  // Look for a bug when the page opens, but never swap one I'm still working on,
  // and stay out of the way if the one I picked is already coming.
  const onOpen = useEffectEvent(() => {
    if (step.name === 'no server' || (!bug && !wantedBug)) void tryAgain()
  })
  useEffect(() => {
    if (open) onOpen()
  }, [open])

  const onMove = useCallback(
    async (move: string) => {
      if (!bug) return
      // Moving a piece on a card, or after the last one, is just playing around.
      if (step.name === 'exploring' || step.name === 'cards') {
        setStep({ name: 'exploring', moves: [...movesPlayed(step), move] })
        return
      }
      setStep({ name: 'checking' })
      try {
        const answer = await tryMove(bug, move)
        if (answer.good) {
          setStep({ name: 'solved', move, answer })
        } else {
          setResets((count) => count + 1)
          setNext((next) => next && { ...next, bug: { ...bug, times_solved: answer.times_solved } })
          setStep({ name: 'wrong', answer })
        }
        if (answer.times_solved !== bug.times_solved) countFixed?.()
      } catch {
        setStep({ name: 'no server' })
      }
    },
    [bug, step, countFixed],
  )

  const lookAtAnswer = async () => {
    if (!bug) return
    try {
      const { good_moves, why } = await showMe(bug)
      setStep({ name: 'shown', goodMoves: good_moves, why })
    } catch {
      setStep({ name: 'no server' })
    }
  }

  const explore = (moves: string[] = []) => setStep({ name: 'exploring', moves })

  const { title, detail } = whatToSay(step, bug, words)
  const moves = movesPlayed(step)
  const done = step.name === 'solved' || step.name === 'shown'
  const cards = bug ? cardsFor(bug, step) : []
  const showCard = (at: number) =>
    at < cards.length ? setStep({ name: 'cards', cards, at }) : explore()
  const solved = step.name === 'solved' ? step.answer.times_solved : (bug?.times_solved ?? 0)
  const canShowMe =
    (step.name === 'my turn' && step.canShowMe) ||
    (step.name === 'wrong' && step.answer.can_show_me)
  const nextBug = warmUp ? (
    <button onClick={warmUp.onNext}>Next</button>
  ) : (
    <button onClick={loadNextBug}>Next bug</button>
  )

  return (
    <Page
      title={title}
      detail={detail}
      actions={
        <>
          {bug && step.name !== 'exploring' && step.name !== 'cards' && (
            <div className="progress">
              {warmUp ? (
                <Progress solved={warmUp.at} total={warmUp.total} />
              ) : (
                <Progress solved={solved} total={bug.times_to_fix} />
              )}
              {!done && !warmUp && <span>{howFar(bug, words)}</span>}
            </div>
          )}
          {done && (
            <div className="buttons">
              <button className="quiet" onClick={() => showCard(0)}>
                {cards.length ? 'See why' : 'Explore'}
              </button>
              {nextBug}
            </div>
          )}
          {step.name === 'cards' && (
            <CardButtons at={step.at} count={cards.length} onShow={showCard}>
              {nextBug}
            </CardButtons>
          )}
          {step.name === 'exploring' && (
            <ExploreButtons moves={moves} onChange={explore}>
              {nextBug}
            </ExploreButtons>
          )}
          {canShowMe && <button onClick={lookAtAnswer}>Show me</button>}
          {step.name === 'no server' && <button onClick={tryAgain}>Try again</button>}
        </>
      }
    >
      {/* Hold the board's place while it loads, so nothing jumps. */}
      {bug ? (
        <Board
          position={positionAfter(bug.position, moves)}
          mySide={whoseTurn(bug.position)}
          lastMove={moves.at(-1) ?? bug.their_move}
          arrows={whereToPoint(step)}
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

function howFar(bug: Bug, words: LookWords) {
  const left = bug.times_to_fix - bug.times_solved
  return left === 0 ? words.check : words.daysLeft(left === 1 ? '1 day' : `${left} days`)
}

/** Every move on the board since the bug started. */
function movesPlayed(step: Step): string[] {
  if (step.name === 'solved') return [step.move]
  if (step.name === 'cards') return [step.cards[step.at].move]
  if (step.name === 'exploring') return step.moves
  return []
}

/** The moves I can flip through once a bug is done. */
function cardsFor(bug: Bug, step: Step) {
  if (step.name === 'cards') return step.cards
  if (step.name === 'solved') return makeCards(bug, step.answer.good_moves!, step.answer.why)
  if (step.name === 'shown') return makeCards(bug, step.goodMoves, step.why)
  return []
}

/** Point at what a card is about, or at the best move if I didn't find that one. */
function whereToPoint(step: Step): string[] {
  if (step.name === 'cards') return step.cards[step.at].arrows
  if (step.name === 'shown') return [step.goodMoves[0]]
  if (step.name === 'solved' && !step.answer.best) return [step.answer.good_moves![0]]
  return []
}
