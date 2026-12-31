import { expect, test } from 'vitest'

import type { Lesson, Puzzle, PuzzleAnswer } from './api'
import { puzzleInWords } from './puzzleWords'
import { themeInWords } from './themes'

// They play f2g3. Then I find e6e7, they play b2b1, and so on, for three moves.
const PUZZLE: Puzzle = {
  id: 'abc12',
  position: 'r6k/pp2r2p/4Rp1Q/3p4/8/1N1P2R1/PqP2bPP/7K b - - 0 24',
  their_move: 'f2g3',
  moves_to_find: 3,
  seen_before: false,
  level: 600,
}

const DONE: PuzzleAnswer = {
  good: true,
  done: true,
  reply: null,
  problem: null,
  why: ['Takes their rook.', 'Threatens checkmate.', 'Takes back their queen.'].map((reason) => ({
    reason,
    arrows: [],
  })),
  themes: ['fork', 'long'],
  first_try: true,
  level: 620,
  found: null,
}

const LESSON: Lesson = {
  id: 'every-check',
  name: 'Look at every check',
  remember: 'Look at every check you have.',
  found: 0,
  to_find: 5,
  cards: [],
}

const LINE = ['f2g3', 'e6e7', 'b2b1', 'b3c1', 'b1c1', 'h6c1']
const solved = (answer: Partial<PuzzleAnswer> = {}) =>
  ({ name: 'solved', answer: { ...DONE, ...answer }, line: LINE, why: DONE.why! }) as const

test('says what they did and how many moves to find', () => {
  const words = puzzleInWords({ name: 'my turn' }, PUZZLE, ['f2g3'])
  expect(words.title).toBe('Their bishop just moved to g3. What’s your best move?')
  expect(words.detail).toBe('You’re white. There are 3 moves to find.')

  const again = { ...PUZZLE, seen_before: true, moves_to_find: 1 }
  const { detail } = puzzleInWords({ name: 'my turn' }, again, ['f2g3'])
  expect(detail).toBe('You missed this one before. There’s 1 move to find.')
})

test('says their answer once it’s on the board', () => {
  const waiting = puzzleInWords({ name: 'their turn', reply: 'b2b1' }, PUZZLE, ['f2g3', 'e6e7'])
  expect(waiting.detail).toBe('')
  const played = puzzleInWords({ name: 'my turn' }, PUZZLE, ['f2g3', 'e6e7', 'b2b1'])
  expect(played.detail).toBe('They play queen to b1.')
})

test('says how it went', () => {
  const first = puzzleInWords(solved(), PUZZLE, LINE)
  expect(first.title).toBe('You got it.')
  expect(first.detail).toBe('A fork: one piece attacks two things at once. Your level went up 20, to 620.')

  const easy = puzzleInWords(solved({ level: 600 }), PUZZLE, LINE)
  expect(easy.detail).toContain('Your level is 600.')

  const late = puzzleInWords(solved({ first_try: false }), PUZZLE, LINE)
  expect(late.title).toBe('There it is.')
  expect(late.detail).toContain('again in a few days')
})

test('in a lesson it reminds me of the idea, and says how far I am', () => {
  const start = puzzleInWords({ name: 'my turn' }, PUZZLE, ['f2g3'], LESSON)
  expect(start.detail).toBe('You’re white. Look at every check you have.')

  const after = (answer: Partial<PuzzleAnswer>) =>
    puzzleInWords(solved(answer), PUZZLE, LINE, LESSON)
  expect(after({ found: 2 }).detail).toBe('That’s 2 of 5.')
  expect(after({ found: 5 }).title).toBe('That’s all 5. Lesson done.')
  expect(after({ found: 6 }).detail).toBe('You already finished this lesson.')
  expect(after({ found: 2, first_try: false }).title).toBe('There it is.')
})

test('the warm-up says nothing about my level', () => {
  const after = (answer: Partial<PuzzleAnswer>) =>
    puzzleInWords(solved(answer), PUZZLE, LINE, undefined, true)
  expect(after({}).title).toBe('You got it.')
  expect(after({}).detail).not.toContain('level')
  expect(after({ first_try: false }).detail).toContain('You get this one again in a few days.')
})

test('explains the most useful theme, or none', () => {
  expect(themeInWords(['short', 'fork', 'backRankMate'])).toContain('back rank')
  expect(themeInWords(['short', 'middlegame'])).toBe('')

  const noTheme = puzzleInWords(solved({ themes: ['short'] }), PUZZLE, LINE)
  expect(noTheme.detail).toBe('Your level went up 20, to 620.')
})

test('has one card for each of my moves', () => {
  const card = (at: number) => ({ name: 'cards', line: LINE, why: DONE.why!, at }) as const
  expect(puzzleInWords(card(0), PUZZLE, LINE)).toEqual({
    title: 'Move 1 of 3: rook takes e7.',
    detail: 'Takes their rook.',
  })
  expect(puzzleInWords(card(2), PUZZLE, LINE).title).toBe('Move 3 of 3: queen takes c1.')

  const onlyOne = { ...card(0), line: LINE.slice(0, 2) }
  expect(puzzleInWords(onlyOne, PUZZLE, []).title).toBe('Rook takes e7.')
})

test('says what a wrong move does to me, if there is something to say', () => {
  const wrong = (problem: string | null) =>
    puzzleInWords({ name: 'wrong', problem }, PUZZLE, ['f2g3']).detail
  expect(wrong(null)).toBe('What can you check, capture or threaten?')
  expect(wrong('That puts your queen in danger.')).toBe(
    'That puts your queen in danger. What else can you check, capture or threaten?',
  )
})
