import { expect, test } from 'vitest'

import { gameInWords, positionAfter } from './explore'

const START = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'
const CAN_PROMOTE = '8/P6k/8/8/8/8/8/K7 w - - 0 1'
const NO_MOVES_LEFT = '7k/5Q2/6K1/8/8/8/8/8 b - - 0 1'

test('plays moves for both sides', () => {
  expect(positionAfter(START, [])).toBe(START)
  expect(positionAfter(START, ['e2e4', 'e7e5'])).toContain('4p3/4P3')
  expect(positionAfter(CAN_PROMOTE, ['a7a8q'])).toContain('Q7')
})

test('says whose turn it is from my side of the board', () => {
  const afterOne = positionAfter(START, ['e2e4'])
  expect(gameInWords(START, 'w')).toBe('Your move.')
  expect(gameInWords(afterOne, 'w')).toBe('Their move.')
  expect(gameInWords(afterOne, 'b')).toBe('Your move.')
})

test('notices checks, checkmate and a draw', () => {
  const check = positionAfter(START, ['e2e4', 'f7f6', 'd1h5'])
  expect(gameInWords(check, 'w')).toBe('Their king is in check.')
  expect(gameInWords(check, 'b')).toBe('Your king is in check.')

  const checkmate = positionAfter(START, ['f2f3', 'e7e5', 'g2g4', 'd8h4'])
  expect(gameInWords(checkmate, 'b')).toBe('Checkmate. You win.')
  expect(gameInWords(checkmate, 'w')).toBe('Checkmate. They win.')

  expect(gameInWords(NO_MOVES_LEFT, 'w')).toBe('It’s a draw.')
})
