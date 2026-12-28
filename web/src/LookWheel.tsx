import type { Look } from './looks'
import type { Direction } from './turnThePage'

/** Two arrows that turn the whole app to another look. In between is a small piece of this one. */
export function LookWheel({ look, onTurn }: { look: Look; onTurn: (to: Direction) => void }) {
  const { name, Progress } = look
  return (
    <div className="look-wheel" role="group" aria-label="Look">
      <button aria-label="Previous look" onClick={() => onTurn('left')}>
        <Arrow points="9,2 2,9 9,16" />
      </button>
      <span className="sign" aria-hidden="true">
        <Progress solved={1} total={1} />
      </span>
      <span className="name" aria-live="polite">
        {name}
      </span>
      <button aria-label="Next look" onClick={() => onTurn('right')}>
        <Arrow points="2,2 9,9 2,16" />
      </button>
    </div>
  )
}

function Arrow({ points }: { points: string }) {
  return (
    <svg viewBox="0 0 11 18" aria-hidden="true">
      <polyline points={points} />
    </svg>
  )
}
