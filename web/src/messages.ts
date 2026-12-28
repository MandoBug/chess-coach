// What the page says at each step. Plain words, no scolding.

import type { Answer, Bug, Reasons } from './api'
import { type Card, cardInWords } from './cards'
import { gameInWords, positionAfter, whoseTurn } from './explore'
import { dayInWords, moveInWords, myMoveInWords, theirMoveInWords } from './words'

export type Step =
  | { name: 'loading' }
  | { name: 'my turn'; canShowMe: boolean }
  | { name: 'checking' }
  | { name: 'wrong'; canShowMe: boolean }
  | { name: 'solved'; move: string; answer: Answer }
  | { name: 'shown'; goodMoves: string[]; why: Reasons }
  | { name: 'cards'; cards: Card[]; at: number }
  | { name: 'exploring'; moves: string[] }
  | { name: 'nothing to fix'; processing: number }
  | { name: 'no server' }

export function whatToSay(step: Step, bug: Bug | null): { title: string; detail: string } {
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
      return {
        title: 'Not that one. Try again.',
        detail: step.canShowMe
          ? 'Keep going, or look at the answer and get it tomorrow.'
          : 'What can you check, capture or threaten?',
      }
    case 'solved':
      return solved(bug, step.answer)
    case 'shown':
      return {
        title: `The best move was ${moveInWords(bug.position, step.goodMoves[0])}.`,
        detail: 'This one comes back tomorrow.',
      }
    case 'cards':
      return cardInWords(bug, step.cards[step.at])
    case 'exploring':
      return {
        title: gameInWords(positionAfter(bug.position, step.moves), whoseTurn(bug.position)),
        detail: 'You move both sides now. Nothing here is saved.',
      }
  }
}

function whatHappened(bug: Bug) {
  const played = `On ${dayInWords(bug.played_on)}, ${myMoveInWords(bug.position, bug.my_move)}.`
  return bug.kind === 'missed checkmate'
    ? `${played} You had a quick checkmate instead.`
    : `${played} There was a much better move.`
}

function solved(bug: Bug, answer: Answer) {
  const best = answer.good_moves![0]
  return {
    title: answer.best
      ? 'That’s the best move.'
      : `Good move. Even better was ${moveInWords(bug.position, best)}.`,
    detail: whatNow(bug, answer),
  }
}

function whatNow(bug: Bug, answer: Answer) {
  if (answer.times_solved === bug.times_solved) {
    return 'It wasn’t your first try, so it comes back tomorrow.'
  }
  if (answer.times_solved === bug.times_to_fix) return 'You fixed this bug.'
  return `First try, so that’s ${answer.times_solved} of ${bug.times_to_fix} days.`
}

function nothingToFix(processing: number) {
  if (processing > 0) {
    const games = processing === 1 ? '1 game' : `${processing} games`
    return { title: 'Nothing to fix yet.', detail: `Still checking ${games}. Give it a minute.` }
  }
  return { title: 'Nothing to fix today.', detail: 'Go play a game. New bugs show up after.' }
}
