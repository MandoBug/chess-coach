import { expect, test } from 'vitest'

import type { RatedGame } from './api'
import { changes, ratingInWords, ratingScale, recordInWords, withSign } from './stats'

const play = (...ratings: number[]): RatedGame[] =>
  ratings.map((rating) => ({
    played_on: '2026-12-27T08:00:00Z',
    color: 'white',
    rating,
    result: 'won',
    how: 'checkmate',
  }))

const say = (...ratings: number[]) => {
  const { title, detail } = ratingInWords({ kind: 'rapid', games: play(...ratings) }, false)
  return `${title} ${detail}`
}

test('says my rating and how far it moved', () => {
  expect(say(140)).toContain('Your rapid rating is 140. That’s after 1 game.')
  expect(say(140, 269, 360)).toContain('Your rapid rating is 360. Up 220 since your first game.')
  expect(say(500, 420)).toContain('Down 80 since')
  expect(say(500, 520, 500)).toContain('The same as after your first game.')
})

test('stops warning about a new rating after enough games', () => {
  expect(say(...Array(19).fill(500))).toContain('jump around')
  expect(say(...Array(20).fill(500))).not.toContain('jump around')
})

test('counts wins, losses and draws', () => {
  const [a, b, c] = play(1, 2, 3)
  expect(recordInWords([a, { ...b, result: 'lost' }])).toBe('You won 1 and lost 1.')
  expect(recordInWords([a, { ...b, result: 'drew' }, c])).toBe('You won 2, lost 0 and drew 1.')
})

test('shows how much each game changed my rating', () => {
  expect(changes(play(140, 269, 257))).toEqual([null, 129, -12])
  expect([129, -12, 0].map(withSign)).toEqual(['+129', '−12', '0'])
})

test('puts every rating between round numbers', () => {
  expect(ratingScale([140, 269, 360])).toEqual([100, 200, 300, 400])
  expect(ratingScale([400])).toEqual([400, 420, 440])
  expect(ratingScale([812, 1390])).toEqual([800, 1000, 1200, 1400])
})
