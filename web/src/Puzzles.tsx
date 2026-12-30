import { useState } from 'react'

import { FindTheMove } from './FindTheMove'
import type { Look } from './looks'
import { OneLesson } from './OneLesson'
import { type Practice, PracticeMenu } from './PracticeMenu'
import { SpotTheDanger } from './SpotTheDanger'

/** All the ways to practice, and a menu to pick one. */
export function Puzzles({ open, look }: { open: boolean; look: Look }) {
  const [practice, setPractice] = useState<Practice>('puzzles')
  const [inMenu, setInMenu] = useState(false)
  // Picking a lesson always starts it from its first board, even if it's the same one again.
  const [lesson, setLesson] = useState({ id: '', visit: 0 })

  const pick = (practice: Practice) => {
    if (practice !== 'puzzles' && practice !== 'danger') {
      setLesson({ id: practice, visit: lesson.visit + 1 })
    }
    setPractice(practice)
    setInMenu(false)
  }
  const openMenu = () => setInMenu(true)
  const menuButton = (
    <button className="quiet" onClick={openMenu}>
      All practice
    </button>
  )
  // Only one is on the screen. The others are hidden and wait for me.
  const isOpen = (name: Practice) => !inMenu && practice === name

  return (
    <>
      <div className="content" hidden={!inMenu}>
        <PracticeMenu open={open && inMenu} onPick={pick} />
      </div>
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
      {lesson.id && (
        <div className="content" hidden={!isOpen(lesson.id)}>
          <OneLesson
            key={lesson.visit}
            id={lesson.id}
            open={open && isOpen(lesson.id)}
            look={look}
            onLeave={openMenu}
          >
            {menuButton}
          </OneLesson>
        </div>
      )}
    </>
  )
}
