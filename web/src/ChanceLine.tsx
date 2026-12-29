import type { MouseEvent } from 'react'

import type { Review } from './api'
import { moveNumber } from './reviewWords'

interface Props {
  review: Review
  /** Open the moment closest to where I clicked. */
  onChoose: (moment: number) => void
}

/** How likely I was to win, after every move. Filled marks went well and empty ones did not. */
export function ChanceLine({ review: { chances, moments }, onChoose }: Props) {
  const last = chances.length - 1
  // Places on the chart, in percent.
  const across = (ply: number) => (ply / last) * 100
  const line = chances.map((chance, ply) => `${across(ply)},${100 - chance}`).join(' ')

  const chooseNearest = (event: MouseEvent<HTMLDivElement>) => {
    if (!moments.length) return
    const { left, width } = event.currentTarget.getBoundingClientRect()
    const place = ((event.clientX - left) / width) * 100
    const distances = moments.map(({ ply }) => Math.abs(across(ply) - place))
    onChoose(distances.indexOf(Math.min(...distances)))
  }

  return (
    <div className="rating-line" role="img" aria-label="My chance of winning after every move">
      <div className="plot chances" onClick={chooseNearest}>
        {[100, 50, 0].map((chance) => (
          <span key={chance} className="scale" style={{ top: `${100 - chance}%` }}>
            {chance}%
          </span>
        ))}
        <svg viewBox="0 0 100 100" preserveAspectRatio="none">
          <polygon points={`0,50 ${line} 100,50`} />
          <polyline points={line} />
        </svg>
        {moments.map(({ ply, kind }) => (
          <i
            key={ply}
            className={`mark ${kind === 'caught' ? 'won' : 'lost'}`}
            style={{ left: `${across(ply)}%`, top: `${100 - chances[ply]}%` }}
          />
        ))}
      </div>
      <div className="days">
        <span>Start</span>
        <span>Your chance of winning</span>
        <span>Move {moveNumber(last)}</span>
      </div>
    </div>
  )
}
