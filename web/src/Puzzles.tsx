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

  const pick = (practice: Practice) => {
    setPractice(practice)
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
      {/* These two are only hidden, so the board I was on waits for me. */}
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
      {/* The warm-up and the lessons start over every time I pick them. */}
      {isOpen('warm-up') && (
        <div className="content">
          <WarmUp open={open} look={look}>
            {menuButton}
          </WarmUp>
        </div>
      )}
      {!inMenu && isLesson && (
        <div className="content">
          <OneLesson id={practice} open={open} look={look} onLeave={openMenu}>
            {menuButton}
          </OneLesson>
        </div>
      )}
    </>
  )
}
