import { useCallback, useEffect, useState } from 'react'

import { type Game, getGames, getReview, type Moment, type Review } from './api'
import { Board } from './Board'
import { ChanceLine } from './ChanceLine'
import { ExploreButtons } from './DoneButtons'
import { positionAfter, whoseTurn } from './explore'
import { GamesTable } from './GamesTable'
import { Page } from './Page'
import { gameStory, momentInWords, playingAround } from './reviewWords'
import { useAnswer } from './useAnswer'
import { useNewGames } from './useNewGames'

/** How often to ask if Stockfish is done with a game. */
const ASK_AGAIN = 3000

interface Props {
  open: boolean
  /** Go and solve a bug from this game. */
  onSolve: (bug: number) => void
}

/** What happened in a game: the whole story first, then every moment worth a look. */
export function GameReview({ open, onSolve }: Props) {
  const { answer, noServer, askAgain } = useAnswer(getGames, open)
  const [chosen, setChosen] = useState<string | null>(null)
  const [at, setAt] = useState<number | null>(null)

  const games = answer?.games ?? []
  // Nothing chosen means the newest one.
  const game = games.find((game) => game.id === chosen) ?? games[0]
  const review = useReview(game, open)

  const choose = (id: string | null) => {
    setChosen(id)
    setAt(null)
  }
  const showNewest = useCallback(() => {
    choose(null)
    void askAgain()
  }, [askAgain])
  const { looking, lookForNewGames } = useNewGames(open, showNewest)

  // Keep asking while Stockfish is busy, so the review opens by itself.
  const busy = games.some(({ status }) => status === 'waiting' || status === 'checking')
  useEffect(() => {
    if (!open || !busy) return
    const timer = setInterval(askAgain, ASK_AGAIN)
    return () => clearInterval(timer)
  }, [open, busy, askAgain])

  if (review && at !== null) {
    return (
      <LookAtMoment
        key={`${review.id} ${at}`}
        moment={review.moments[at]}
        isLast={at === review.moments.length - 1}
        onBack={() => setAt(at === 0 ? null : at - 1)}
        onNext={() => setAt(at === review.moments.length - 1 ? null : at + 1)}
        onSolve={onSolve}
      />
    )
  }

  const { title, detail } = wholeStory(game, review, answer !== null, noServer)
  return (
    <Page
      title={title}
      detail={detail}
      actions={
        noServer ? (
          <button onClick={askAgain}>Try again</button>
        ) : (
          <div className="buttons">
            <button className="quiet" disabled={looking !== 'New game?'} onClick={lookForNewGames}>
              {looking}
            </button>
            {review && review.moments.length > 0 && (
              <button onClick={() => setAt(0)}>Go through it</button>
            )}
          </div>
        )
      }
    >
      {game ? (
        <div className="stats">
          {review && review.my_moves > 0 ? (
            <ChanceLine review={review} onChoose={setAt} />
          ) : (
            <div />
          )}
          <GamesTable games={games} chosen={game.id} onChoose={choose} />
        </div>
      ) : (
        !answer && !noServer && <div />
      )}
    </Page>
  )
}

/** The review of this game, or null while it is loading or still being checked. */
function useReview(game: Game | undefined, open: boolean): Review | null {
  const id = game?.status === 'done' ? game.id : null
  const ask = useCallback(async () => (id ? getReview(id) : null), [id])
  const { answer } = useAnswer(ask, open)
  return answer && answer.id === id ? answer : null
}

function wholeStory(
  game: Game | undefined,
  review: Review | null,
  loaded: boolean,
  noServer: boolean,
) {
  if (noServer) return { title: 'Can’t reach your server.', detail: 'Is Tailscale on?' }
  if (!loaded) return { title: 'Looking at your games.', detail: '' }
  if (!game) return { title: 'No games yet.', detail: 'Play one on Chess.com and come back.' }
  return gameStory(game, review)
}

/** How long I see the board before my move, so I know where I was. */
const LOOK_FIRST = 600

interface MomentProps {
  moment: Moment
  isLast: boolean
  onBack: () => void
  onNext: () => void
  onSolve: (bug: number) => void
}

/** One move of mine: what I played, what they could do about it, and what was better. */
function LookAtMoment({ moment, isLast, onBack, onNext, onSolve }: MomentProps) {
  const { better, bug, position } = moment
  const [showBetter, setShowBetter] = useState(false)
  // Starts empty, so I see the board before my move first.
  const [moves, setMoves] = useState<string[]>([])
  const [extra, setExtra] = useState<string[]>([])

  useEffect(() => {
    const timer = setTimeout(() => setMoves([moment.move]), LOOK_FIRST)
    return () => clearTimeout(timer)
  }, [moment])

  const flip = () => {
    setMoves([showBetter ? moment.move : better!.move])
    setShowBetter(!showBetter)
  }

  const exploring = extra.length > 0
  const onBoard = [...moves, ...extra]
  const { title, detail } = exploring
    ? playingAround(moment, onBoard)
    : momentInWords(moment, showBetter)
  const arrows = exploring || !moves.length ? [] : showBetter ? better!.arrows : moment.arrows
  const next = (
    <button data-key="ArrowRight" onClick={onNext}>
      {isLast ? 'Done' : 'Next'}
    </button>
  )

  return (
    <Page
      title={title}
      detail={detail}
      actions={
        exploring ? (
          <ExploreButtons moves={extra} onChange={setExtra}>
            {next}
          </ExploreButtons>
        ) : (
          <div className="buttons">
            <button className="quiet" data-key="ArrowLeft" onClick={onBack}>
              Back
            </button>
            {better && (
              <button className="quiet" onClick={flip}>
                {showBetter ? 'My move' : 'Better move'}
              </button>
            )}
            {bug && !bug.solved && (
              <button className="quiet" onClick={() => onSolve(bug.id)}>
                Solve it
              </button>
            )}
            {next}
          </div>
        )
      }
    >
      <Board
        position={positionAfter(position, onBoard)}
        mySide={whoseTurn(position)}
        lastMove={onBoard.at(-1) ?? moment.their_move}
        arrows={arrows}
        canMove={moves.length > 0}
        resets={0}
        onMove={(move) => setExtra([...extra, move])}
      />
    </Page>
  )
}
