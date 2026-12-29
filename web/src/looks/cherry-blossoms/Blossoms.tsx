import type { CSSProperties } from 'react'

import { inTens } from '../inTens'
import branchPhone from './branch-phone.webp'
import branch from './branch.webp'
import { Butterfly } from './Butterfly'
import nightPhone from './night-phone.webp'
import night from './night.webp'
import { Twig } from './Twig'

// Where each petal starts, in percent of the screen from the left and the top.
// Then how big it is in pixels, and how many seconds it takes to fall.
const PETALS = [
  [-12, -4, 18, 19],
  [2, -4, 15, 23],
  [14, -4, 20, 17],
  [27, -4, 16, 21],
  [38, -4, 19, 18],
  [51, -4, 15, 24],
  [63, -4, 18, 20],
  [76, -4, 16, 22],
  [6, 52, 20, 21],
  [16, 60, 17, 18],
  [24, 50, 19, 23],
  [33, 58, 16, 19],
]

// Where the butterflies fly, in percent of the picture: from the left and from the top.
// Then the color of the high wings and the low wings. None of them is pink, so they stand out.
const BUTTERFLIES: [number, number, string, string][] = [
  [76, 10, '#6fc3ff', '#3f86e0'],
  [90, 36, '#ffc85c', '#f09a3e'],
  [58, 28, '#a5d65a', '#6fa832'],
  [86, -2, '#d9b8ff', '#a07be8'],
]

/** Every bug I fix opens a flower. After 10, the caterpillar turns into a butterfly and stays. */
export function Blossoms({ fixed }: { fixed: number }) {
  const { done, now } = inTens(fixed)
  const butterflies = now === 10 ? done + 1 : done

  return (
    <div className="blossoms" aria-hidden="true">
      <Scene className="night" wide={night} phone={nightPhone} />
      <div className="branch">
        <Scene wide={branch} phone={branchPhone} />
        <Twig flowers={now} />
      </div>
      {BUTTERFLIES.slice(0, butterflies).map(([left, top, high, low], i) => (
        <Butterfly
          key={i}
          high={high}
          low={low}
          style={{ left: `${left}%`, top: `${top}%`, animationDelay: `0s, ${i * -4.1}s` }}
        />
      ))}
      {PETALS.map((petal, i) => (
        <i key={i} className="petal" style={fall(petal, i)} />
      ))}
    </div>
  )
}

/** The phone gets its own, smaller picture. */
function Scene({ wide, phone, className }: { wide: string; phone: string; className?: string }) {
  return (
    <picture>
      <source media="(min-width: 900px)" srcSet={wide} />
      <img className={className} src={phone} alt="" />
    </picture>
  )
}

/** Each petal has its own shape, and is already part of the way down when the page opens. */
function fall([left, top, size, seconds]: number[], i: number): CSSProperties {
  return {
    left: `${left}vw`,
    top: `${top}vh`,
    width: `${size}px`,
    height: `${size}px`,
    backgroundPositionX: `${(i % 8) * -size}px`,
    animationDuration: `${seconds}s, ${3 + (i % 4)}s`,
    animationDelay: `${i * -5.3}s`,
  }
}
