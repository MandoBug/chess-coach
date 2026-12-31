// What the page says at each step. Plain words, no scolding.

import type { Answer, Bug, Reasons } from './api'
import { type Card, cardInWords } from './cards'
import { gameInWords, PLAYING_AROUND, positionAfter, whoseTurn } from './explore'
import type { LookWords } from './looks'
import { afterWrongTry, dayInWords, moveInWords, myMoveInWords, theirMoveInWords } from './words'

export type Step =
  | { name: 'loading' }
  | { name: 'my turn'; canShowMe: boolean }
  | { name: 'checking' }
  | { name: 'wrong'; answer: Answer }
  | { name: 'solved'; move: string; answer: Answer }
  | { name: 'shown'; goodMoves: string[]; why: Reasons }
  | { name: 'cards'; cards: Card[]; at: number }
  | { name: 'exploring'; moves: string[] }
  | { name: 'nothing to fix'; processing: number }
  | { name: 'no server' }

interface Message {
  title: string
  detail: string
}

export function whatToSay(step: Step, bug: Bug | null, words: LookWords): Message {
  if (step.name === 'loading') return { title: 'Getting your next bug.', detail: '' }
  if (step.name === 'nothing to fix') return nothingToFix(step.processing)
  if (step.name === 'no server' || !bug) {
    return { title: 'Can’t reach your server.', detail: 'Is Tailscale on?' }
  }

  switch (step.name) {
    case 'my turn':
    case 'checking':
      return {
        title: `${theirMoveInWords(bug.position, bug.their_move)} What did you miss?`,
        detail: whatHappened(bug),
      }
    case 'wrong':
      return { title: 'Not that one. Try again.', detail: afterWrong(bug, step.answer, words) }
    case 'solved':
      return solved(bug, step.answer, words)
    case 'shown':
      return {
        title: `The best move was ${moveInWords(bug.position, step.goodMoves[0])}.`,
        detail: isSafe(bug) ? 'It’s still fixed, so don’t worry.' : 'This one comes back tomorrow.',
      }
    case 'cards':
      return cardInWords(bug, step.cards[step.at])
    case 'exploring':
      return {
        title: gameInWords(positionAfter(bug.position, step.moves), whoseTurn(bug.position)),
        detail: PLAYING_AROUND,
      }
  }
}

/** I fixed it before, and nothing can open it again right now. That's how it is in a warm-up. */
const isSafe = (bug: Bug) => !bug.is_check && bug.times_solved === bug.times_to_fix

/** Did this try just open a fixed bug again? */
const failedCheck = (bug: Bug, answer: Answer) =>
  bug.is_check && answer.times_solved < bug.times_to_fix

function whatHappened(bug: Bug) {
  if (bug.is_check || isSafe(bug)) return 'You fixed this one before. Still see it?'
  const played = `On ${dayInWords(bug.played_on)}, ${myMoveInWords(bug.position, bug.my_move)}.`
  return bug.kind === 'missed checkmate'
    ? `${played} You had a quick checkmate instead.`
    : `${played} There was a much better move.`
}

function afterWrong(bug: Bug, answer: Answer, words: LookWords) {
  if (answer.can_show_me && isSafe(bug)) return 'Keep going, or look at the answer.'
  if (answer.can_show_me) return 'Keep going, or look at the answer and get it tomorrow.'
  if (failedCheck(bug, answer)) return words.lost
  return afterWrongTry(answer.problem)
}

function solved(bug: Bug, answer: Answer, words: LookWords) {
  const best = answer.good_moves![0]
  return {
    title: answer.best
      ? 'That’s the best move.'
      : `Good move. Even better was ${moveInWords(bug.position, best)}.`,
    detail: whatNow(bug, answer, words),
  }
}

function whatNow(bug: Bug, answer: Answer, words: LookWords) {
  if (isSafe(bug)) return 'You fixed this one, and you still see it.'
  const fixed = answer.times_solved === bug.times_to_fix
  if (bug.is_check && fixed) return 'You still have it, so this one is fixed for good.'
  if (answer.times_solved <= bug.times_solved) {
    return 'It wasn’t your first try, so it comes back tomorrow.'
  }
  if (fixed) return `You fixed this bug. ${words.fixed}`
  return `First try, so that’s ${answer.times_solved} of ${bug.times_to_fix} days.`
}

function nothingToFix(processing: number) {
  if (processing > 0) {
    const games = processing === 1 ? '1 game' : `${processing} games`
    return { title: 'Nothing to fix yet.', detail: `Still checking ${games}. Give it a minute.` }
  }
  return { title: 'Nothing to fix today.', detail: 'Do a few puzzles, or go play a game. New bugs show up after.' }
}
