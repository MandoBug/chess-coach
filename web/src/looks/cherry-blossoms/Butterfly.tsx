import type { CSSProperties } from 'react'

/** The color of the high wings and the color of the low wings. */
interface Colors {
  high: string
  low: string
}

/** What the caterpillar turns into when his whole branch is in bloom. */
export function Butterfly({ high, low, style }: Colors & { style: CSSProperties }) {
  return (
    <svg className="butterfly" viewBox="0 0 100 84" style={style}>
      <Wings high={high} low={low} />
      <g transform="translate(100) scale(-1 1)">
        <Wings high={high} low={low} />
      </g>
      <path className="feelers" d="M49 24C47 15 42 9 36 7M51 24c2-9 7-15 13-17" />
      <path className="body" d="M50 21c4 0 4 6 4 14 0 12-2 24-4 30-2-6-4-18-4-30 0-8 0-14 4-14z" />
    </svg>
  )
}

/** The two wings on one side. */
function Wings({ high, low }: Colors) {
  return (
    <g className="wings">
      <path fill={low} d="M52 42c16-3 32 6 30 20-2 13-15 16-22 7-6-8-8-17-8-27z" />
      <path fill={high} d="M52 40C56 17 74 2 92 5c9 2 7 17 1 26-8 12-26 15-41 9z" />
      <path className="light" d="M56 36c5-13 15-22 26-23 4 1 2 8-2 13-6 7-14 10-24 10z" />
      <circle className="dot" cx="86" cy="15" r="3" />
      <circle className="dot" cx="81" cy="26" r="2.4" />
      <circle className="dot" cx="72" cy="61" r="3" />
    </g>
  )
}
