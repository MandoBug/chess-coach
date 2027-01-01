import { useState } from 'react'

import { FindTheMove } from './FindTheMove'
import type { Look } from './looks'
import { OneLesson } from './OneLesson'
import { type Practice, PracticeMenu } from './PracticeMenu'
import { SpotTheDanger } from './SpotTheDanger'
import { WarmUp } from './WarmUp'

/** All the ways to practice, and a menu to pick one. */
export function Puzzles({ open, look }: { open: boolean; look: Look }) {
  const [practice, setPractice] = useState<Practice>('puzzles')
  const [inMenu, setInMenu] = useState(false)
  // A new number starts the warm-up or the lesson over.
  const [visit, setVisit] = useState(0)
  const [warmedUp, setWarmedUp] = useState(false)

  /** The same thing again goes on where I was. Anything else starts at the beginning. */
  const pick = (picked: Practice) => {
    if (picked !== practice || warmedUp) setVisit(visit + 1)
    setWarmedUp(false)
    setPractice(picked)
    setInMenu(false)
  }
  const openMenu = () => setInMenu(true)
  const menuButton = (
    <button className="quiet" onClick={openMenu}>
      All practice
    </button>
  )
  const isOpen = (name: Practice) => !inMenu && practice === name
  const isLesson = !['warm-up', 'puzzles', 'danger'].includes(practice)

  return (
    <>
      <div className="content" hidden={!inMenu}>
        <PracticeMenu open={open && inMenu} onPick={pick} />
      </div>
      {/* The ones I'm not looking at are only hidden, so my place waits for me. */}
      <div className="content" hidden={!isOpen('puzzles')}>
        <FindTheMove open={open && isOpen('puzzles')} look={look}>
          {menuButton}
        </FindTheMove>
      </div>
      <div className="content" hidden={!isOpen('danger')}>
        <SpotTheDanger open={open && isOpen('danger')} look={look}>
          {menuButton}
        </SpotTheDanger>
      </div>
      {practice === 'warm-up' && (
        <div className="content" hidden={inMenu} key={visit}>
          <WarmUp open={open && !inMenu} look={look} onDone={() => setWarmedUp(true)}>
            {menuButton}
          </WarmUp>
        </div>
      )}
      {isLesson && (
        <div className="content" hidden={inMenu} key={visit}>
          <OneLesson id={practice} open={open && !inMenu} look={look} onLeave={openMenu}>
            {menuButton}
          </OneLesson>
        </div>
      )}
    </>
  )
}
