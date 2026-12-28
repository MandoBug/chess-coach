/** A bud, an opening flower and a full bloom. Each one lights up when I get it right. */
export function Flowers({ solved, total }: { solved: number; total: number }) {
  return (
    <span className="flowers" role="img" aria-label={`${solved} of ${total} flowers open`}>
      {Array.from({ length: total }, (_, i) => (
        <i key={i} className={i < solved ? 'open' : ''} />
      ))}
    </span>
  )
}
