/** One block for each time I got it right. Gold ones are placed. */
export function Blocks({ solved, total }: { solved: number; total: number }) {
  return (
    <svg
      className="blocks"
      viewBox={`0 0 ${total * 30 - 4} 28`}
      role="img"
      aria-label={`${solved} of ${total} blocks placed`}
    >
      {Array.from({ length: total }, (_, i) => (
        <g key={i} transform={`translate(${i * 30} 0)`} className={i < solved ? 'placed' : ''}>
          <path className="top" d="M13 1l12 6-12 6-12-6z" />
          <path className="left" d="M1 7l12 6v14l-12-6z" />
          <path className="right" d="M25 7l-12 6v14l12-6z" />
        </g>
      ))}
    </svg>
  )
}
