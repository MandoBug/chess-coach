import { useEffect, useState } from 'react'
import { flushSync } from 'react-dom'

import { type Look, looks } from './looks'
import { getReady } from './looks/getReady'
import { wantsLessMotion } from './motion'

export type Direction = 'left' | 'right'

/** The look I picked. This browser keeps a copy, so the right one is there from the start. */
export function useLook() {
  const [look, setLook] = useState(savedLook)
  useEffect(() => saveLook(look), [look])

  // The wheel moves one stop at a time, so get the looks on both sides ready.
  useEffect(() => {
    void everythingIsHere().then(() => {
      getReady(nextTo(look, 'left'))
      getReady(nextTo(look, 'right'))
    })
  }, [look])

  const turnWheel = (direction: Direction) =>
    turnThePage(direction, () => flushSync(() => setLook((now) => nextTo(now, direction))))

  return { look, turnWheel }
}

/** The looks go around in a circle, so there is always another one. */
export function nextTo(look: Look, direction: Direction): Look {
  const step = direction === 'right' ? 1 : -1
  return looks[(looks.indexOf(look) + step + looks.length) % looks.length]
}

/** The old look rolls off one side while the new one rolls in. layout.css says how. */
function turnThePage(direction: Direction, change: () => void) {
  if (!document.startViewTransition || wantsLessMotion()) {
    change()
    return
  }
  document.documentElement.dataset.turn = direction
  const turn = document.startViewTransition(async () => {
    change()
    await everythingIsHere()
  })
  // A second click ends this turn early. That is fine.
  turn.ready.catch(() => {})
}

/** Wait for the new pictures and letters, so nothing pops in halfway. */
async function everythingIsHere() {
  const pieces = [...document.querySelectorAll('piece')].map(pictureOf)
  const pictures = [...document.images, ...pieces]
  await Promise.all(pictures.map((picture) => picture.decode().catch(() => {})))
  await document.fonts.ready
}

/** The pieces get their pictures from the look's style.css, so I have to ask for those by hand. */
function pictureOf(piece: Element) {
  const picture = new Image()
  picture.src = getComputedStyle(piece).backgroundImage.slice('url("'.length, -'")'.length)
  return picture
}

// The browser can block this in a private window. Then I just get the first look.

function savedLook(): Look {
  try {
    const saved = localStorage.getItem('look')
    return looks.find((look) => look.className === saved) ?? looks[0]
  } catch {
    return looks[0]
  }
}

function saveLook(look: Look) {
  try {
    localStorage.setItem('look', look.className)
  } catch {
    // Nothing to do. It still works until I close the page.
  }
}
