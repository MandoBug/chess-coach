import { useEffect, useRef, useState } from 'react'
import { flushSync } from 'react-dom'

import { type Look, looks } from './looks'
import { getReady } from './looks/getReady'
import { keepHere, lookHere, lookOnServer, saveOnServer } from './myLook'
import { type Direction, everythingIsHere, turnThePage } from './turnThePage'

/** The look on the screen, and the wheel that changes it. */
export function useLook() {
  const [look, setLook] = useState(lookHere)
  // Where the wheel is going. With fast clicks it is ahead of the screen.
  const goingTo = useRef(look)

  const turnTo = (next: Look, direction: Direction) => {
    goingTo.current = next
    keepHere(next)
    turnThePage(direction, () => flushSync(() => setLook(next)))
  }

  const turnWheel = (direction: Direction) => {
    const next = nextTo(goingTo.current, direction)
    turnTo(next, direction)
    void saveOnServer(next)
  }

  // When I open the app or come back to it, follow what I picked on my other devices.
  useEffect(() => {
    const follow = async () => {
      if (document.hidden) return
      const before = goingTo.current
      const saved = await lookOnServer()
      const iTurnedIt = goingTo.current !== before
      if (saved && saved !== before && !iTurnedIt) turnTo(saved, 'right')
    }
    void follow()
    document.addEventListener('visibilitychange', follow)
    return () => document.removeEventListener('visibilitychange', follow)
  }, [])

  // The wheel moves one stop at a time, so get the looks on both sides ready.
  useEffect(() => {
    void everythingIsHere().then(() => {
      getReady(nextTo(look, 'left'))
      getReady(nextTo(look, 'right'))
    })
  }, [look])

  return { look, turnWheel }
}

/** The looks go around in a circle, so there is always another one. */
export function nextTo(look: Look, direction: Direction): Look {
  const step = direction === 'right' ? 1 : -1
  return looks[(looks.indexOf(look) + step + looks.length) % looks.length]
}
