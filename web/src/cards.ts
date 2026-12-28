// After a bug is done, I flip through its moves: my old one, the best one, then the other good ones.

import type { Bug, Reasons } from './api'
import { moveInWords } from './words'

export interface Card {
  kind: 'old' | 'best' | 'good'
  move: string
  reason: string
  /** What they do about it, or null if the game is over. */
  reply: string | null
}

export function makeCards(bug: Bug, goodMoves: string[], why: Reasons): Card[] {
  if (!why) return []
  const [best, ...others] = goodMoves
  return [
    { kind: 'old' as const, move: bug.my_move },
    { kind: 'best' as const, move: best },
    ...others.map((move) => ({ kind: 'good' as const, move })),
  ].map((card) => ({ ...card, ...why[card.move] }))
}

export function cardInWords(bug: Bug, { kind, move, reason }: Card) {
  const starts = { old: 'You played', best: 'Best:', good: 'Also good:' }
  return { title: `${starts[kind]} ${moveInWords(bug.position, move)}.`, detail: reason }
}
