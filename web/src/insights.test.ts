import { expect, test } from 'vitest'

import type { Insights } from './api'
import { lossesInWords, timeInWords, whatIsTrue } from './insights'

function after(games: number, atTheEnd = games): Insights {
  return {
    games,
    lost: 2,
    lost_on_time: 1,
    games_for_clock: 10,
    games_for_mistakes: 50,
    parts: [
      { name: 'start', first_move: 1, games, mistakes: 1, seconds: 100 },
      { name: 'middle', first_move: 11, games, mistakes: 20, seconds: 300 },
      { name: 'end', first_move: 26, games: atTheEnd, mistakes: 5, seconds: 400 },
    ],
  }
}

const say = (insights: Insights) => {
  const { title, detail } = whatIsTrue(insights, false)
  return `${title} ${detail}`
}

test('makes no claim before there are enough games', () => {
  expect(say(after(0))).toContain('No games yet.')
  expect(say(after(9))).toContain('Not enough games yet.')
})

test('trusts my clock before it trusts my mistakes', () => {
  expect(say(after(10))).toContain('The end takes the most time.')
  expect(say(after(49))).not.toContain('Most mistakes')
  expect(say(after(50))).toContain('Most mistakes per game: the middle.')
})

test('leaves out a part that too few games got to', () => {
  expect(say(after(60, 9))).toContain('The middle takes the most time.')
  expect(say({ ...after(60, 9) })).toContain('Most mistakes per game: the middle.')
})

test('says how I lost', () => {
  const lost = (lost: number, lost_on_time: number) =>
    lossesInWords({ ...after(5), lost, lost_on_time })
  expect(lost(0, 0)).toBe('You lost 0 of 5 games.')
  expect(lost(1, 1)).toBe('You lost 1 of 5 games, on time.')
  expect(lost(2, 1)).toBe('You lost 2 of 5 games, 1 on time.')
  expect(lost(2, 2)).toBe('You lost 2 of 5 games, both on time.')
  expect(lost(3, 3)).toBe('You lost 3 of 5 games, all on time.')
})

test('shows seconds like a chess clock', () => {
  expect([0, 57, 60, 212].map(timeInWords)).toEqual(['0:00', '0:57', '1:00', '3:32'])
})
