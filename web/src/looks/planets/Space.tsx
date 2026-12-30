import type { CSSProperties } from 'react'

import { inTens } from '../inTens'
import { Planet } from './Planet'
import starsPhone from './stars-phone.webp'
import stars from './stars.webp'

// Where the 10 moons are, in percent of the picture: from the left and from the top.
// Then how wide each one is, which of the 4 kinds it is, and how many seconds it drifts one way.
const MOONS = [
  [80, 15, 7, 0, 17],
  [13, 76, 5, 1, 12],
  [64, 3, 9, 2, 20],
  [31, 94, 6.5, 3, 15],
  [93, 38, 5, 1, 14],
  [23, 8, 8, 0, 19],
  [83, 97, 6, 2, 13],
  [3, 56, 4.5, 3, 11],
  [44, -4, 5, 1, 16],
  [57, 100, 7.5, 0, 18],
]

// Where the small planets are, one for every 10 moons.
const SMALL_PLANETS = [
  [104, 8],
  [-7, 20],
  [105, 78],
  [-6, 98],
]

// A few stars that twinkle, in percent of the screen.
const STARS = [
  [4, 17],
  [12, 68],
  [31, 6],
  [38, 47],
  [58, 11],
  [74, 5],
  [90, 24],
  [97, 71],
]

/** Every bug I fix becomes a moon. After 10 they all join a small planet, and new ones can come. */
export function Space({ fixed }: { fixed: number }) {
  const { done, now } = inTens(fixed)

  return (
    <div className="space" aria-hidden="true">
      <picture>
        <source media="(min-width: 900px)" srcSet={stars} />
        <img className="stars" src={starsPhone} alt="" />
      </picture>
      {STARS.map(([left, top], i) => (
        <i
          key={i}
          className="star"
          style={{ left: `${left}vw`, top: `${top}vh`, animationDelay: `${i * -1.7}s` }}
        />
      ))}
      <div className="system">
        <Planet />
        {SMALL_PLANETS.slice(0, done).map(([left, top], i) => (
          <i
            key={i}
            className="small-planet"
            style={{ left: `${left}%`, top: `${top}%`, '--kind': i } as CSSProperties}
          />
        ))}
        {MOONS.slice(0, now).map(([left, top, wide, kind, seconds], i) => (
          <i
            key={i}
            className="moon"
            style={
              {
                left: `${left}%`,
                top: `${top}%`,
                width: `${wide}%`,
                '--kind': kind,
                animationDuration: `900ms, ${seconds}s`,
                animationDelay: `${i * 90}ms, ${i * -3.7}s`,
              } as CSSProperties
            }
          />
        ))}
      </div>
    </div>
  )
}
