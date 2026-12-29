import { expect, test } from 'vitest'

import type { Bug } from './api'
import { cardInWords, makeCards } from './cards'

const MY_FIRST_BUG: Bug = {
  id: 4,
  kind: 'worst move',
  position: 'r2q1rk1/pp3ppp/2p2n2/2b5/B1N5/2N2n2/PPPP2PP/R1BQRK2 b - - 0 14',
  played_on: '2026-12-27T08:08:56Z',
  their_move: 'e5c4',
  my_move: 'd8d4',
  times_solved: 1,
  times_to_fix: 3,
  is_check: false,
  can_show_me: false,
}

const WHY = {
  f6g4: { reason: 'Nothing big right away.', reply: 'g2f3' },
  d8d4: { reason: 'Your knight on f3 was in danger.', reply: 'd1f3' },
  f3h2: { reason: 'Gives check.', reply: 'f1e2' },
}

test('starts with my old move, then the best one, then the others', () => {
  const cards = makeCards(MY_FIRST_BUG, ['f3h2', 'f6g4'], WHY)
  expect(cards.map((card) => cardInWords(MY_FIRST_BUG, card).title)).toEqual([
    'You played queen to d4.',
    'Best: knight takes h2.',
    'Also good: knight to g4.',
  ])
  expect(cards[0]).toMatchObject({ reason: 'Your knight on f3 was in danger.', reply: 'd1f3' })
})

test('has no cards while the server is still working out the reasons', () => {
  expect(makeCards(MY_FIRST_BUG, ['f3h2'], null)).toEqual([])
})
