/** An orbit that closes one part at a time. When it's whole, there is a moon in it. */
export function Orbit({ solved, total }: { solved: number; total: number }) {
  // The way around is 100 long, so each part is easy to measure. A single part has no gaps.
  const gap = total > 1 ? 7 : 0
  const part = 100 / total - gap

  return (
    <svg
      className={`orbit ${solved >= total ? 'whole' : ''}`}
      viewBox="0 0 42 42"
      role="img"
      aria-label={`${solved} of ${total} parts of the orbit`}
    >
      {Array.from({ length: total }, (_, i) => (
        <circle
          key={i}
          className={i < solved ? 'part done' : 'part'}
          cx="21"
          cy="21"
          r="17"
          pathLength="100"
          strokeDasharray={`${part} ${100 - part}`}
          strokeDashoffset={-(i * (part + gap) + gap / 2)}
        />
      ))}
      <circle className="middle" cx="21" cy="21" r="7.5" />
    </svg>
  )
}
