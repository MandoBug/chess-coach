import { beforeEach, expect, test, vi } from 'vitest'

import { looks } from './looks'
import { keepHere, lookHere, lookOnServer, saveOnServer } from './myLook'

const [blocks, cherry] = looks

let onServer: string | null
let serverIsUp: boolean

beforeEach(() => {
  onServer = null
  serverIsUp = true

  const notes = new Map<string, string>()
  vi.stubGlobal('localStorage', {
    getItem: (name: string) => notes.get(name) ?? null,
    setItem: (name: string, value: string) => notes.set(name, value),
  })
  vi.stubGlobal('fetch', async (_: string, send?: { body: string }) => {
    if (!serverIsUp) throw new Error('down')
    if (send) onServer = JSON.parse(send.body).look
    return Response.json({ look: onServer })
  })
})

async function pick(look: typeof blocks) {
  keepHere(look)
  await saveOnServer(look)
}

test('a new browser gets the look I picked somewhere else', async () => {
  onServer = cherry.className
  expect(lookHere()).toBe(blocks)
  expect(await lookOnServer()).toBe(cherry)
})

test('a pick waits here while the server is down, then gets saved', async () => {
  serverIsUp = false
  await pick(cherry)
  expect(lookHere()).toBe(cherry)
  expect(await lookOnServer()).toBeUndefined()

  serverIsUp = true
  expect(await lookOnServer()).toBe(cherry)
  expect(onServer).toBe(cherry.className)
})

test('once my pick is saved, a newer one from my phone wins', async () => {
  await pick(cherry)
  onServer = blocks.className
  expect(await lookOnServer()).toBe(blocks)
})
