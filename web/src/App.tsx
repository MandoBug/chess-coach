import { useCallback, useEffect, useState } from 'react'

import { getFixed } from './api'
import { FixBugs } from './FixBugs'
import { GameReview } from './GameReview'
import { LookWheel } from './LookWheel'
import { MyStats } from './MyStats'
import { Puzzles } from './Puzzles'
import { useAnswer } from './useAnswer'
import { useKeys } from './useKeys'
import { useLook } from './useLook'
import { usePageChange } from './usePageChange'

const PAGES = [
  { address: '#', name: 'Bugs', Content: FixBugs },
  { address: '#puzzles', name: 'Puzzles', Content: Puzzles },
  { address: '#games', name: 'Games', Content: GameReview },
  { address: '#stats', name: 'Stats', Content: MyStats },
]

/** The picture and the links stay put. Only the page in front of them changes. */
export function App() {
  const { look, turnWheel } = useLook()
  const { className, sky, Picture, pageChange } = look
  const { answer: fixed, askAgain: countFixed } = useAnswer(getFixed, true)
  const address = useAddress()
  const here = PAGES.find((page) => page.address === address) ?? PAGES[0]
  const { shown, phase } = usePageChange(here, pageChange)
  useKeys()

  // A bug I want to solve right now, from the review of a game.
  const [wantedBug, setWantedBug] = useState<{ id: number } | null>(null)
  const solve = useCallback((id: number) => {
    // A new object every time, so asking for the same bug again works too.
    setWantedBug({ id })
    location.hash = ''
  }, [])

  return (
    <main className={`page ${className}`}>
      <meta name="theme-color" content={sky} />

      <nav>
        {PAGES.map((page) => (
          <a
            key={page.address}
            href={page.address}
            aria-current={page === here ? 'page' : undefined}
          >
            {page.name}
          </a>
        ))}
        <LookWheel look={look} onTurn={turnWheel} />
      </nav>

      <div className="picture">
        <Picture fixed={fixed?.count ?? 0} />
      </div>

      {/* Pages I leave are only hidden, so a bug I'm working on is still there when I come back. */}
      {PAGES.map((page) => (
        <section key={page.address} className={`content ${phase}`} hidden={page !== shown}>
          <page.Content
            open={page === here}
            look={look}
            countFixed={countFixed}
            wantedBug={wantedBug}
            onSolve={solve}
          />
        </section>
      ))}
    </main>
  )
}

/** The part of the address after the #, so the back button and reload both work. */
function useAddress() {
  const [address, setAddress] = useState(window.location.hash)
  useEffect(() => {
    const update = () => setAddress(window.location.hash)
    window.addEventListener('hashchange', update)
    return () => window.removeEventListener('hashchange', update)
  }, [])
  return address
}
