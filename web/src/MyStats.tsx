import { useState } from 'react'

import { getStats, type RatedGame } from './api'
import { Page } from './Page'
import { RatingLine } from './RatingLine'
import { changes, day, ratingInWords, recordInWords, withSign } from './stats'
import { useAnswer } from './useAnswer'

/** As many as fit under the chart on a small phone. */
const LAST_GAMES = 5

/** My rating over time, and how my last games ended. */
export function MyStats({ open }: { open: boolean }) {
  const { answer: stats, noServer, askAgain } = useAnswer(getStats, open)

  const { title, detail } = ratingInWords(stats, noServer)

  return (
    <Page
      title={title}
      detail={detail}
      actions={
        noServer ? (
          <button onClick={askAgain}>Try again</button>
        ) : (
          <span>{stats && recordInWords(stats.games)}</span>
        )
      }
    >
      {stats && stats.games.length > 0 ? (
        // A new game starts it over, so it points at the newest one again.
        <RatingAndGames key={stats.games.length} games={stats.games} />
      ) : (
        !stats && !noServer && <div />
      )}
    </Page>
  )
}

function RatingAndGames({ games }: { games: RatedGame[] }) {
  const [chosen, setChosen] = useState(games.length - 1)
  const change = changes(games)

  // The table shows the game I'm pointing at, and the ones right before it.
  const last = Math.max(chosen, Math.min(LAST_GAMES, games.length) - 1)
  const shown = games.map((_, i) => i).slice(Math.max(0, last - LAST_GAMES + 1), last + 1)

  return (
    <div className="stats">
      <RatingLine games={games} chosen={chosen} onChoose={setChosen} />
      <table>
        <tbody>
          {shown.reverse().map((i) => (
            <tr key={i} className={i === chosen ? 'chosen' : ''}>
              <td>
                <i className={`mark ${games[i].result}`} /> {games[i].result}
              </td>
              <td>{games[i].how}</td>
              <td>{day(games[i].played_on)}</td>
              <td>{games[i].rating}</td>
              <td>{change[i] === null ? '' : withSign(change[i])}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
