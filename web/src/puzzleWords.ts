// What the puzzles page says at each step.

import type { Lesson, Puzzle, PuzzleAnswer, Why } from './api'
import { gameInWords, PLAYING_AROUND, positionAfter, whoseTurn } from './explore'
import { themeInWords } from './themes'
import { afterWrongTry, moveInWords, theirMoveInWords } from './words'

export type PuzzleStep =
  | { name: 'loading' }
  | { name: 'their turn'; reply: string }
  | { name: 'my turn' }
  | { name: 'checking' }
  | { name: 'wrong'; problem: string | null }
  /** From here on, the line is every move from both sides, and there is one why for each of mine. */
  | { name: 'solved'; answer: PuzzleAnswer; line: string[]; why: Why[] }
  | { name: 'shown'; line: string[]; themes: string[]; why: Why[] }
  | { name: 'cards'; line: string[]; why: Why[]; at: number }
  | { name: 'exploring'; line: string[]; extra: string[] }
  | { name: 'no puzzles' }
  /** Remembers what I was doing, so I can pick up from there. */
  | { name: 'no server'; tryAgain: () => void }

const COMES_BACK = 'You get this one again in a few days.'

/** The moves on the board start with theirs, then mine, then theirs again. */
export function puzzleInWords(
  step: PuzzleStep,
  puzzle: Puzzle | null,
  moves: string[],
  lesson?: Lesson,
  isWarmUp = false,
) {
  if (step.name === 'loading') return { title: 'Getting a puzzle.', detail: '' }
  if (step.name === 'no puzzles' && lesson) {
    return { title: 'No more puzzles here.', detail: 'You did all the ones that fit this lesson.' }
  }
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
      return moves.length < 2 ? start(puzzle, lesson) : keepGoing(puzzle, moves)
    case 'wrong':
      return { title: 'Not that one. Try again.', detail: afterWrongTry(step.problem) }
    case 'solved':
      if (lesson) return solvedInLesson(lesson, step.answer)
      if (isWarmUp) return solvedInWarmUp(step.answer)
      return solved(puzzle, step.answer)
    case 'shown':
      return {
        title: 'Here’s how it goes.',
        detail: together(themeInWords(step.themes), COMES_BACK),
      }
    case 'cards':
      return { title: cardTitle(puzzle, step.line, step.at), detail: step.why[step.at].reason }
    case 'exploring': {
      const now = positionAfter(puzzle.position, [...step.line, ...step.extra])
      return { title: gameInWords(now, mySide(puzzle)), detail: PLAYING_AROUND }
    }
  }
}

/** They move first in every puzzle, so I'm the side that goes after that. */
export const mySide = (puzzle: Puzzle) =>
  whoseTurn(positionAfter(puzzle.position, [puzzle.their_move]))

function start(puzzle: Puzzle, lesson?: Lesson) {
  const now = positionAfter(puzzle.position, [puzzle.their_move])
  const { moves_to_find: count } = puzzle
  const toFind = count === 1 ? 'There’s 1 move to find.' : `There are ${count} moves to find.`
  const me = `You’re ${mySide(puzzle) === 'w' ? 'white' : 'black'}.`
  return {
    title: `${theirMoveInWords(now, puzzle.their_move)} What’s your best move?`,
    detail: puzzle.seen_before
      ? `You missed this one before. ${toFind}`
      : `${me} ${lesson?.remember ?? toFind}`,
  }
}

function keepGoing(puzzle: Puzzle, moves: string[]) {
  const itsMine = moves.length % 2 === 0
  if (itsMine) return { title: 'Yes. Keep going.', detail: '' }
  const before = positionAfter(puzzle.position, moves.slice(0, -1))
  return { title: 'Yes. Keep going.', detail: `They play ${moveInWords(before, moves.at(-1)!)}.` }
}

/** Like "Rook to d8.", or "Move 1 of 3: rook to d8." when there was more to find. */
function cardTitle(puzzle: Puzzle, line: string[], at: number) {
  const before = positionAfter(puzzle.position, line.slice(0, 2 * at + 1))
  const move = moveInWords(before, line[2 * at + 1])
  const count = line.length / 2
  return count === 1
    ? `${move[0].toUpperCase()}${move.slice(1)}.`
    : `Move ${at + 1} of ${count}: ${move}.`
}

function solved(puzzle: Puzzle, answer: PuzzleAnswer) {
  const theme = themeInWords(answer.themes!)
  if (!answer.first_try) {
    return { title: 'There it is.', detail: together(theme, COMES_BACK) }
  }
  if (puzzle.seen_before) return { title: 'You got it this time.', detail: theme }
  const up = answer.level - puzzle.level
  // An easy one can be worth less than 1 point.
  const level = up > 0 ? `Your level went up ${up}, to ${answer.level}.` : `Your level is ${answer.level}.`
  return { title: 'You got it.', detail: together(theme, level) }
}

/** Lessons don't move my level, so this says how far I am instead. */
function solvedInLesson({ to_find }: Lesson, { first_try, found }: PuzzleAnswer) {
  if (!first_try) return { title: 'There it is.', detail: COMES_BACK }
  if (found! < to_find) return { title: 'You got it.', detail: `That’s ${found} of ${to_find}.` }
  if (found! > to_find) return { title: 'You got it.', detail: 'You already finished this lesson.' }
  return {
    title: `That’s all ${to_find}. Lesson done.`,
    detail: 'Look for this in your next game. You can also keep going here.',
  }
}

/** The warm-up doesn't move my level either. */
function solvedInWarmUp({ first_try, themes }: PuzzleAnswer) {
  const theme = themeInWords(themes!)
  return first_try
    ? { title: 'You got it.', detail: theme }
    : { title: 'There it is.', detail: together(theme, COMES_BACK) }
}

/** Some puzzles have no theme I explain, and then only the second part is left. */
const together = (...parts: string[]) => parts.filter(Boolean).join(' ')
