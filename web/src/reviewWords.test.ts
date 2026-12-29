import { expect, test } from 'vitest'

import type { Game, Moment, Review } from './api'
import { gameStory, momentInWords, moveNumber, whereItTurned } from './reviewWords'

const GAME: Game = {
  id: '1',
  played_on: '2026-12-27T08:00:00Z',
  color: 'black',
  result: 'lost',
  how: 'your time ran out',
  status: 'done',
  mistakes: 1,
}

const MISTAKE: Moment = {
  kind: 'mistake',
  ply: 4,
  position: 'rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq - 0 2',
  their_move: 'g2g4',
  move: 'd7d6',
  reason: 'You had checkmate in 1 move, and this let it go.',
  arrows: [],
  better: { move: 'd8h4', reason: 'Checkmate.', arrows: [] },
  bug: null,
}

const { status: _, ...ENDED } = GAME
const REVIEW: Review = {
  ...ENDED,
  chances: [50, 48, 55, 90, 30, 32],
  my_moves: 2,
  moments: [MISTAKE],
}

test('tells the story of a game', () => {
  expect(gameStory(GAME, REVIEW)).toEqual({
    title: '1 mistake.',
    detail: 'You lost on time. 1 of your 2 moves were fine. It turned on move 2.',
  })
  const caught = { ...MISTAKE, kind: 'caught' as const, ply: 6 }
  const clean = { ...REVIEW, result: 'won' as const, how: 'checkmate', mistakes: 0, moments: [caught] }
  expect(gameStory(GAME, clean)).toEqual({
    title: 'No mistakes. 1 good catch.',
    detail: 'You won by checkmate. 2 of your 2 moves were fine.',
  })
})

test('says how it ended in a normal sentence', () => {
  const ending = (result: Game['result'], how: string) =>
    gameStory(GAME, { ...REVIEW, result, how }).detail.split('.')[0]
  expect(ending('won', 'they gave up')).toBe('You won because they gave up')
  expect(ending('won', 'their time ran out')).toBe('You won on time')
  expect(ending('drew', 'stalemate')).toBe('It was a draw: stalemate')
  expect(ending('drew', 'agreed to a draw')).toBe('You both agreed to a draw')
})

test('has little to say about a game without moves', () => {
  const empty = { ...REVIEW, result: 'won' as const, how: 'they left', my_moves: 0, moments: [] }
  expect(gameStory(GAME, empty).detail).toBe('You won because they left. Nothing to look at here.')
})

test('says so while Stockfish is still busy, or gave up', () => {
  expect(gameStory({ ...GAME, status: 'waiting' }, null).title).toBe('Checking this game.')
  expect(gameStory({ ...GAME, status: 'failed' }, null).title).toBe('This game didn’t work.')
})

test('finds the move where I went from winning to losing', () => {
  // Two times below half. The second drop was bigger.
  const later = { ...MISTAKE, ply: 8 }
  const chances = [50, 48, 55, 60, 45, 70, 80, 95, 20]
  expect(whereItTurned({ ...REVIEW, chances, moments: [MISTAKE, later] })).toBe(
    'It turned on move 4.',
  )
  // I was losing the whole time, so it never turned.
  expect(whereItTurned({ ...REVIEW, chances: [50, 40, 30, 30, 10] })).toBe('')
})

test('names what I did, and what was better', () => {
  expect(momentInWords(MISTAKE, false)).toEqual({
    title: 'Mistake: pawn to d6.',
    detail: 'Move 2. You had checkmate in 1 move, and this let it go.',
  })
  expect(momentInWords(MISTAKE, true)).toEqual({
    title: 'Better: queen to h4.',
    detail: 'Checkmate.',
  })
})

test('counts one move for both sides together', () => {
  expect([1, 2, 5, 6].map(moveNumber)).toEqual([1, 1, 3, 3])
})
