import type { PointerEvent } from 'react'

import type { RatedGame } from './api'
import { day, ratingScale } from './stats'

interface Props {
  games: RatedGame[]
  /** The game I'm pointing at. */
  chosen: number
  onChoose: (game: number) => void
}

/** With more games than this, the marks run into each other and the line is enough. */
const ROOM_FOR_MARKS = 25

/** My rating after every game. Filled marks are wins and empty ones are not. */
export function RatingLine({ games, chosen, onChoose }: Props) {
  const scale = ratingScale(games.map((game) => game.rating))
  const bottom = scale[0]
  const top = scale.at(-1)!

  // Places on the chart, in percent.
  const across = (game: number) => (games.length === 1 ? 50 : (game / (games.length - 1)) * 100)
  const down = (rating: number) => ((top - rating) / (top - bottom)) * 100

  const chooseNearest = (event: PointerEvent<HTMLDivElement>) => {
    const { left, width } = event.currentTarget.getBoundingClientRect()
    const place = Math.min(1, Math.max(0, (event.clientX - left) / width))
    onChoose(Math.round(place * (games.length - 1)))
  }

  return (
    <div
      className="rating-line"
      role="img"
      aria-label={`My rating after each of ${games.length} games. The last ones are in the table below.`}
    >
      <div className="plot" onPointerMove={chooseNearest} onPointerDown={chooseNearest}>
        {scale.map((rating) => (
          <span key={rating} className="scale" style={{ top: `${down(rating)}%` }}>
            {rating}
          </span>
        ))}
        <svg viewBox="0 0 100 100" preserveAspectRatio="none">
          <polyline points={games.map((game, i) => `${across(i)},${down(game.rating)}`).join(' ')} />
        </svg>
        {games.map(
          (game, i) =>
            (games.length <= ROOM_FOR_MARKS || i === chosen) && (
              <i
                key={game.played_on}
                className={`mark ${game.result} ${i === chosen ? 'chosen' : ''}`}
                style={{ left: `${across(i)}%`, top: `${down(game.rating)}%` }}
              />
            ),
        )}
      </div>
      <div className="days">
        <span>{day(games[0].played_on)}</span>
        {games.length > 1 && <span>{day(games.at(-1)!.played_on)}</span>}
      </div>
    </div>
  )
}
