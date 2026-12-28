// Where my look is kept. This browser has a copy, so the right one is there from the start.
// The server has the real one, so all my devices match. The last one saved wins.

import { getLook, putLook } from './api'
import { type Look, looks } from './looks'

const COPY = 'look'
const NOT_SAVED = 'look-not-saved'

/** What this browser remembers. The first look if it is new here. */
export function lookHere(): Look {
  return named(read(COPY)) ?? looks[0]
}

export function keepHere(look: Look) {
  write(COPY, look.className)
}

export function saveOnServer(look: Look) {
  return inOrder(() => send(look))
}

/** What the server has. If a pick from here is still waiting, that one goes first. */
export function lookOnServer(): Promise<Look | undefined> {
  return inOrder(async () => {
    if (read(NOT_SAVED)) await send(lookHere())
    const { look } = await getLook()
    return named(look)
  })
}

/** The note only goes away once the server has my pick. If it is down, the note stays. */
async function send(look: Look) {
  write(NOT_SAVED, 'yes')
  await putLook(look.className)
  write(NOT_SAVED, '')
}

/** One thing at a time, so two fast picks can't arrive the wrong way around. */
let before: Promise<unknown> = Promise.resolve()

function inOrder<T>(job: () => Promise<T>): Promise<T | undefined> {
  const done = before.then(job).catch(() => undefined)
  before = done
  return done
}

const named = (name: string | null) => looks.find((look) => look.className === name)

// The browser can block these in a private window. Then the server is the only one who remembers.

function read(name: string) {
  try {
    return localStorage.getItem(name)
  } catch {
    return null
  }
}

function write(name: string, value: string) {
  try {
    localStorage.setItem(name, value)
  } catch {
    // Nothing to do.
  }
}
