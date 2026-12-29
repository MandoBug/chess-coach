import type { Game } from './api'
import { mistakesInWords } from './reviewWords'
import { day } from './stats'

interface Props {
  games: Game[]
  chosen: string
  onChoose: (id: string) => void
}

/** All my games, newest first. The one I'm looking at stands out. */
export function GamesTable({ games, chosen, onChoose }: Props) {
  return (
    <div className="games">
      <table>
        <tbody>
          {games.map((game) => (
            <tr
              key={game.id}
              className={game.id === chosen ? 'chosen' : ''}
              onClick={() => onChoose(game.id)}
            >
              <td>
                {/* A real button, so this works from the keyboard too. */}
                <button aria-pressed={game.id === chosen}>
                  <i className={`mark ${game.result}`} />
                  {game.result}
                </button>
              </td>
              <td>{game.how}</td>
              <td>{day(game.played_on)}</td>
              <td>{lastColumn(game)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function lastColumn({ status, mistakes }: Game) {
  if (status === 'failed') return 'failed'
  if (status !== 'done') return 'checking'
  return mistakesInWords(mistakes).replace('.', '').toLowerCase()
}
