// What Spot the danger says at each step.

import type { DangerBoard } from './api'
import { moveJustPlayed } from './words'

export type DangerStep =
  | { name: 'loading' }
  | { name: 'my turn' }
  /** After a tap, with the reason the server gave. */
  | { name: 'found'; reason: string }
  | { name: 'not that one'; reason: string }
  | { name: 'does not count' }
  /** With more than one piece, all the reasons would be too much to read. */
  | { name: 'shown'; reason: string | null }
  | { name: 'no boards' }
  | { name: 'no server'; tryAgain: () => void }

export function dangerInWords(step: DangerStep, board: DangerBoard | null, found: number, wrong: number) {
  if (step.name === 'loading') return { title: 'Getting a board.', detail: '' }
  if (step.name === 'no boards') {
    return { title: 'No boards left.', detail: 'Play a few more games and come back.' }
  }
  if (step.name === 'no server' || !board) {
    return { title: 'Can’t reach your server.', detail: 'Is Tailscale on?' }
  }

  const left = board.to_find - found
  switch (step.name) {
    case 'my turn':
      return {
        title: `${moveJustPlayed(board.position, board.last_move, board.me)} What’s in danger?`,
        detail: `Tap ${pieces(board.to_find)} that can be taken for free, from either side.`,
      }
    case 'found':
      return left > 0
        ? { title: `Yes. ${left} more.`, detail: step.reason }
        : { title: allFound(board.to_find, wrong), detail: step.reason }
    case 'not that one':
      return { title: 'That one’s fine.', detail: step.reason }
    case 'does not count':
      return { title: 'Bigger pieces only.', detail: 'Pawns and kings don’t count here.' }
    case 'shown':
      return { title: 'Here’s the danger.', detail: step.reason ?? 'The arrows show who attacks them. Nothing protects them.' }
  }
}

const pieces = (count: number) => (count === 1 ? 'the 1 piece' : `the ${count} pieces`)

function allFound(count: number, wrong: number) {
  const them = count === 1 ? 'it' : count === 2 ? 'both' : `all ${count}`
  return wrong === 0 ? `You saw ${them} right away.` : `You found ${them}.`
}
