import type { CSSProperties } from 'react'

import island from './island.webp'
import ladybug from './ladybug.webp'
import rock from './rock.webp'

// Where things sit on the island, in percent of its width: from the left, from the top, how wide.
const LANTERNS = [
  [33.9, -11.3, 27.7],
  [30.4, 5.4, 34.6],
  [30.4, 28.9, 27.7],
  [54.7, 32.7, 27.7],
  [57.0, 17.4, 27.7],
  [39.1, 18.4, 34.6],
]
const WATER = [
  [51.4, 69.1, 1.7],
  [52.9, 70.5, 1.3],
  [54.4, 71.9, 0.9],
  [52.0, 69.1, 1.7],
  [53.4, 70.5, 1.3],
  [55.0, 71.9, 0.9],
  [52.5, 69.1, 1.7],
]
const FIREFLIES = [
  [61.0, 44.1, 0.8],
  [75.0, 51.8, 0.8],
  [70.5, 51.1, 0.8],
  [13.1, 33.1, 0.8],
  [86.9, 40.3, 0.8],
  [83.6, 19.4, 0.8],
  [48.6, 24.5, 0.8],
  [54.7, 37.4, 0.8],
]

// Where the small rocks with finished towers float: from the left and from the top.
const ROCKS = [
  [89, 74],
  [-6, 72],
  [94, 2],
  [-8, 4],
]

/** With the 10th ring, a tower is a finished rook. */
const RINGS = 10

/** Every bug I fix is a ring on the tower. The ring after a finished tower starts a new one. */
export function Island({ fixed }: { fixed: number }) {
  const finished = Math.max(0, Math.ceil(fixed / RINGS) - 1)
  const rings = fixed - finished * RINGS

  return (
    <div className="island-space" aria-hidden="true">
      <i className="cloud one" />
      <i className="cloud two" />
      <i className="cloud three" />
      <div className="island">
        <img src={island} alt="" />
        <div className="tower">
          {Array.from({ length: rings }, (_, i) => (
            <i key={i} className="ring" style={{ '--place': i } as CSSProperties} />
          ))}
        </div>
        {LANTERNS.map((spot, i) => (
          <i key={i} className="lantern" style={place(spot, i * -0.77)} />
        ))}
        {WATER.map((spot, i) => (
          <i key={i} className="water" style={place(spot, i * -0.37)} />
        ))}
        <i className="ladybug-shadow" />
        <img className="ladybug" src={ladybug} alt="" />
        {FIREFLIES.map((spot, i) => (
          <i key={i} className={`firefly path-${i % 3}`} style={place(spot, i * -1.3)} />
        ))}
        {ROCKS.slice(0, finished).map(([left, top], i) => (
          <img
            key={i}
            className="rock"
            src={rock}
            alt=""
            style={{ left: `${left}cqw`, top: `${top}cqw`, animationDelay: `${i * -2.3}s` }}
          />
        ))}
      </div>
    </div>
  )
}

/** The delay makes sure they don't all move together. */
function place([left, top, width]: number[], delay: number): CSSProperties {
  return {
    left: `${left}cqw`,
    top: `${top}cqw`,
    width: `${width}cqw`,
    height: `${width}cqw`,
    animationDelay: `${delay}s`,
  }
}
