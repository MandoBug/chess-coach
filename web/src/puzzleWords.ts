// What the puzzles page says at each step.

import type { Puzzle, PuzzleAnswer } from './api'
import { positionAfter, whoseTurn } from './explore'
import { themeInWords } from './themes'
import { moveInWords, theirMoveInWords } from './words'

export type PuzzleStep =
  | { name: 'loading' }
  | { name: 'their turn'; reply: string }
  | { name: 'my turn' }
  | { name: 'checking' }
  | { name: 'wrong' }
  | { name: 'solved'; answer: PuzzleAnswer }
  | { name: 'shown'; line: string[]; themes: string[] }
  | { name: 'no puzzles' }
  /** Remembers what I was doing, so I can pick up from there. */
  | { name: 'no server'; tryAgain: () => void }

const COMES_BACK = 'You get this one again in a few days.'

/** The moves on the board start with theirs, then mine, then theirs again. */
export function puzzleInWords(step: PuzzleStep, puzzle: Puzzle | null, moves: string[]) {
  if (step.name === 'loading') return { title: 'Getting a puzzle.', detail: '' }
  if (step.name === 'no puzzles') {
    return { title: 'No puzzles yet.', detail: 'Your server is still getting them from Lichess.' }
  }
  if (step.name === 'no server' || !puzzle) {
    return { title: 'Can’t reach your server.', detail: 'Is Tailscale on?' }
  }

  switch (step.name) {
    case 'their turn':
    case 'my turn':
    case 'checking':
      return moves.length < 2 ? start(puzzle) : keepGoing(puzzle, moves)
    case 'wrong':
      return { title: 'Not that one. Try again.', detail: 'What can you check, capture or threaten?' }
    case 'solved':
      return solved(puzzle, step.answer)
    case 'shown':
      return {
        title: 'Here’s how it goes.',
        detail: together(themeInWords(step.themes), COMES_BACK),
      }
  }
}

function start(puzzle: Puzzle) {
  const now = positionAfter(puzzle.position, [puzzle.their_move])
  const { moves_to_find: count } = puzzle
  const toFind = count === 1 ? 'There’s 1 move to find.' : `There are ${count} moves to find.`
  return {
    title: `${theirMoveInWords(now, puzzle.their_move)} What’s your best move?`,
    detail: puzzle.seen_before
      ? `You missed this one before. ${toFind}`
      : `You’re ${whoseTurn(now) === 'w' ? 'white' : 'black'}. ${toFind}`,
  }
}

function keepGoing(puzzle: Puzzle, moves: string[]) {
  const itsMine = moves.length % 2 === 0
  if (itsMine) return { title: 'Yes. Keep going.', detail: '' }
  const before = positionAfter(puzzle.position, moves.slice(0, -1))
  return { title: 'Yes. Keep going.', detail: `They play ${moveInWords(before, moves.at(-1)!)}.` }
}

function solved(puzzle: Puzzle, answer: PuzzleAnswer) {
  const theme = themeInWords(answer.themes!)
  if (!answer.first_try) {
    return { title: 'There it is.', detail: together(theme, COMES_BACK) }
  }
  if (puzzle.seen_before) return { title: 'You got it this time.', detail: theme }
  const up = answer.level - puzzle.level
  return { title: 'You got it.', detail: together(theme, `Your level went up ${up}.`) }
}

/** Some puzzles have no theme I explain, and then only the second part is left. */
const together = (...parts: string[]) => parts.filter(Boolean).join(' ')
