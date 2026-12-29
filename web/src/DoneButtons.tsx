// The buttons for after a bug or a puzzle is done. The child is always the button to the next one.

import type { ReactNode } from 'react'

interface CardButtonsProps {
  at: number
  count: number
  /** Going past the last card means I want to play on from there. */
  onShow: (at: number) => void
  children: ReactNode
}

export function CardButtons({ at, count, onShow, children }: CardButtonsProps) {
  return (
    <div className="buttons">
      <button
        className="quiet"
        data-key="ArrowLeft"
        disabled={at === 0}
        onClick={() => onShow(at - 1)}
      >
        Back
      </button>
      <button className="quiet" data-key="ArrowRight" onClick={() => onShow(at + 1)}>
        {at < count - 1 ? 'More' : 'Explore'}
      </button>
      {children}
    </div>
  )
}

interface ExploreButtonsProps {
  /** The moves I played around with so far. */
  moves: string[]
  onChange: (moves: string[]) => void
  children: ReactNode
}

export function ExploreButtons({ moves, onChange, children }: ExploreButtonsProps) {
  return (
    <div className="buttons">
      <button
        className="quiet"
        data-key="ArrowLeft"
        disabled={!moves.length}
        onClick={() => onChange(moves.slice(0, -1))}
      >
        Undo
      </button>
      <button className="quiet" disabled={!moves.length} onClick={() => onChange([])}>
        Reset
      </button>
      {children}
    </div>
  )
}
