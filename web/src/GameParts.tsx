import type { ReactNode } from 'react'

import { getInsights, type Part } from './api'
import { gamesInWords, lossesInWords, movesInWords, slowest, timeInWords, whatIsTrue } from './insights'
import { Page } from './Page'
import { useAnswer } from './useAnswer'

interface Props {
  open: boolean
  /** The button that goes back to my rating. */
  children: ReactNode
}

/** Where my time goes and where I make mistakes, in each part of a game. */
export function GameParts({ open, children }: Props) {
  const { answer: insights, noServer, askAgain } = useAnswer(getInsights, open)

  const { title, detail } = whatIsTrue(insights, noServer)
  const longest = Math.max(1, ...(insights?.parts.map((part) => part.seconds) ?? []))

  return (
    <Page
      title={title}
      detail={detail}
      actions={
        noServer ? (
          <button onClick={askAgain}>Try again</button>
        ) : (
          <>
            <span>{insights && lossesInWords(insights)}</span>
            {children}
          </>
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
      <span className="mistakes right">
        {part.mistakes === 1 ? '1 mistake' : `${part.mistakes} mistakes`}
      </span>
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
