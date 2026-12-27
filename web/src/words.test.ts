import { expect, test } from 'vitest'

import { dayInWords, moveInWords, myMoveInWords, theirMoveInWords } from './words'

const START = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'
const CAN_TAKE = 'rnbqkbnr/ppp1pppp/8/3p4/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2'
const CAN_CASTLE = 'rnbqk2r/pppp1ppp/5n2/2b1p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4'
const CAN_PROMOTE = '8/P6k/8/8/8/8/8/K7 w - - 0 1'

test('says moves in plain words', () => {
  expect(moveInWords(START, 'g1f3')).toBe('knight to f3')
  expect(moveInWords(CAN_TAKE, 'e4d5')).toBe('pawn takes d5')
  expect(moveInWords(CAN_CASTLE, 'e1g1')).toBe('castling')
  expect(moveInWords(CAN_PROMOTE, 'a7a8q')).toBe('pawn to a8')
})

test('says what I did in the real game', () => {
  expect(myMoveInWords(START, 'g1f3')).toBe('you moved your knight to f3')
  expect(myMoveInWords(CAN_TAKE, 'e4d5')).toBe('you took on d5 with your pawn')
  expect(myMoveInWords(CAN_CASTLE, 'e1g1')).toBe('you castled')
})

test('says what they just did', () => {
  expect(theirMoveInWords(CAN_TAKE, 'd7d5')).toBe('Their pawn just moved to d5.')
  expect(theirMoveInWords(START, null)).toBe('You move first.')
})

test('uses the day of the week only for this week', () => {
  const now = new Date('2026-12-28T20:00:00Z')
  expect(dayInWords('2026-12-27T20:00:00Z', now)).toBe('Sunday')
  expect(dayInWords('2026-12-10T20:00:00Z', now)).toBe('December 10')
})
