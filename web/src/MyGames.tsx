import { useCallback, useEffect, useState } from 'react'

import { getInsights, type Insights, type Part } from './api'
import { gamesInWords, lossesInWords, movesInWords, slowest, timeInWords, whatIsTrue } from './insights'
import { Page } from './Page'

/** Where my time goes and where my bugs are, in each part of a game. */
export function MyGames() {
  const [insights, setInsights] = useState<Insights | null>(null)
  const [noServer, setNoServer] = useState(false)

  const load = useCallback(async () => {
    try {
      setInsights(await getInsights())
      setNoServer(false)
    } catch {
      setNoServer(true)
    }
  }, [])

  useEffect(() => {
    void load()
  }, [load])

  const { title, detail } = whatIsTrue(insights, noServer)
  const longest = Math.max(1, ...(insights?.parts.map((part) => part.seconds) ?? []))

  return (
    <Page
      title={title}
      detail={detail}
      link={{ to: '#', words: 'Fix bugs' }}
      actions={
        noServer ? (
          <button onClick={load}>Try again</button>
        ) : (
          <span>{insights && lossesInWords(insights)}</span>
        )
      }
    >
      {insights && insights.games > 0 ? (
        <ol className="parts">
          {insights.parts.map((part, i) => (
            <PartOfTheGame
              key={part.name}
              part={part}
              nextPart={insights.parts[i + 1]}
              longest={longest}
              standsOut={part === slowest(insights)}
            />
          ))}
        </ol>
      ) : (
        !insights && !noServer && <div />
      )}
    </Page>
  )
}

interface PartProps {
  part: Part
  nextPart?: Part
  /** The most time any part takes. That one gets the full bar. */
  longest: number
  standsOut: boolean
}

function PartOfTheGame({ part, nextPart, longest, standsOut }: PartProps) {
  return (
    <li className={standsOut ? 'stands-out' : ''}>
      <h2>{part.name}</h2>
      <span className="bugs right">{part.bugs === 1 ? '1 bug' : `${part.bugs} bugs`}</span>
      <span className="quiet">{movesInWords(part, nextPart)}</span>
      <span className="quiet right">{gamesInWords(part)}</span>
      {part.games > 0 && (
        <div className="time">
          <i className="bar" style={{ width: `calc((100% - 7.5em) * ${part.seconds / longest})` }} />
          <span>{timeInWords(part.seconds)} a game</span>
        </div>
      )}
    </li>
  )
}
