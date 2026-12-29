import { expect, test } from 'vitest'

import type { DangerBoard } from './api'
import { dangerInWords } from './dangerWords'

const BOARD: DangerBoard = {
  position: '4k3/8/8/4n3/8/2B5/1P6/4R1K1 b - - 0 1',
  last_move: 'e2e1',
  me: 'white',
  to_find: 2,
}

test('asks what is in danger after the last move', () => {
  expect(dangerInWords({ name: 'my turn' }, BOARD, 0, 0)).toEqual({
    title: 'You just moved your rook to e1. What’s in danger?',
    detail: 'Tap the 2 pieces that can be taken for free, from either side.',
  })
  const theirs = { ...BOARD, me: 'black' as const, to_find: 1 }
  expect(dangerInWords({ name: 'my turn' }, theirs, 0, 0)).toEqual({
    title: 'Their rook just moved to e1. What’s in danger?',
    detail: 'Tap the 1 piece that can be taken for free, from either side.',
  })
})

test('counts down, and says how it went at the end', () => {
  const found = (count: number, wrong = 0) =>
    dangerInWords({ name: 'found', reason: 'Why.' }, BOARD, count, wrong)
  expect(found(1)).toEqual({ title: 'Yes. 1 more.', detail: 'Why.' })
  expect(found(2).title).toBe('You saw both right away.')
  expect(found(2, 3).title).toBe('You found both.')
})
