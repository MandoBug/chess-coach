import { expect, test } from 'vitest'

import type { Answer, Bug } from './api'
import { looks } from './looks'
import { whatToSay } from './messages'

const { words } = looks[0]

const bug: Bug = {
  id: 1,
  kind: 'worst move',
  position: 'rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq - 0 2',
  played_on: '2026-12-27T10:00:00Z',
  their_move: 'g2g4',
  my_move: 'd7d6',
  times_solved: 2,
  times_to_fix: 3,
  is_check: false,
  can_show_me: false,
}
const check: Bug = { ...bug, times_solved: 3, is_check: true }

function answer(good: boolean, times_solved: number): Answer {
  return { good, times_solved, best: good, good_moves: ['d8h4'], problem: null, why: null, can_show_me: false }
}

const afterRight = (bug: Bug, solved: number) =>
  whatToSay({ name: 'solved', move: 'd8h4', answer: answer(true, solved) }, bug, words).detail
const afterWrong = (bug: Bug, solved: number) =>
  whatToSay({ name: 'wrong', answer: answer(false, solved) }, bug, words).detail

test('the third good day fixes the bug', () => {
  expect(afterRight(bug, 3)).toBe('You fixed this bug. A new ring for your tower.')
})

test('passing the check fixes it for good', () => {
  expect(whatToSay({ name: 'my turn', canShowMe: false }, check, words).detail).toMatch('before')
  expect(afterRight(check, 3)).toMatch('for good')
})

test('failing the check costs the ring, and finding it after that does not count', () => {
  expect(afterWrong(check, 0)).toMatch('came loose')
  expect(afterRight(check, 0)).toMatch('wasn’t your first try')
})

test('a wrong try on any other bug costs nothing', () => {
  expect(afterWrong(bug, 2)).toMatch('capture')
})

test('a fixed bug in the warm-up never sounds like it can open again', () => {
  const safe: Bug = { ...bug, times_solved: 3 }
  expect(whatToSay({ name: 'my turn', canShowMe: false }, safe, words).detail).toMatch('before')
  expect(afterRight(safe, 3)).toBe('You fixed this one, and you still see it.')
  const strikes = { ...answer(false, 3), can_show_me: true }
  expect(whatToSay({ name: 'wrong', answer: strikes }, safe, words).detail).not.toMatch('tomorrow')
  const shown = whatToSay({ name: 'shown', goodMoves: ['d8h4'], why: null }, safe, words)
  expect(shown.detail).toMatch('still fixed')
})
