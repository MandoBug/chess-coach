import type { CSSProperties } from 'react'

import caterpillar from './caterpillar.webp'
import twig from './twig.webp'

// Where the 10 buds are, in percent of the picture: from the left and from the top.
const BUDS = [
  [18.2, 52.7],
  [27.9, 77.9],
  [34.8, 46.5],
  [44.7, 76.6],
  [52.0, 48.4],
  [61.6, 76.2],
  [69.3, 50.1],
  [79.2, 73.3],
  [86.6, 46.6],
  [95.2, 66.0],
]

// Where the caterpillar stands with 0 flowers open, with 1, and so on. The last number is
// how much the wood leans there, in degrees.
const STEPS = [
  [9.0, 81.5, -21],
  [25.2, 62.7, -6],
  [28.6, 61.5, -4],
  [42.0, 60.7, 1],
  [46.0, 61.1, 1],
  [59.3, 62.4, 0],
  [63.0, 62.5, 0],
  [76.5, 61.6, -2],
  [80.0, 60.9, -3],
  [93.5, 55.5, -8],
]

/** My own small branch. Every bug I fix opens a flower, and the caterpillar walks up to it. */
export function Twig({ flowers }: { flowers: number }) {
  // With all 10 open he has turned into a butterfly, so he is not here anymore.
  const isHere = flowers < STEPS.length
  const [left, top, lean] = STEPS[isHere ? flowers : STEPS.length - 1]

  return (
    <div className="twig">
      <img src={twig} alt="" />
      {BUDS.slice(0, flowers).map(([left, top], i) => (
        <i
          key={i}
          className="bloom"
          style={{ '--place': i, left: `${left}%`, top: `${top}%` } as CSSProperties}
        />
      ))}
      <img
        className="caterpillar"
        src={caterpillar}
        alt=""
        style={{ left: `${left}%`, top: `${top}%`, rotate: `${lean}deg`, opacity: isHere ? 1 : 0 }}
      />
    </div>
  )
}
