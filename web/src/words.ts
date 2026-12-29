// Turns moves into plain words, so I never have to read "Nxh2+".

import { Chess, type PieceSymbol } from 'chess.js'

const NAMES: Record<PieceSymbol, string> = {
  p: 'pawn',
  n: 'knight',
  b: 'bishop',
  r: 'rook',
  q: 'queen',
  k: 'king',
}

/** Like "knight to f3", "knight takes e5" or "castling". */
export function moveInWords(position: string, move: string): string {
  const { piece, to, captured, san } = play(position, move)
  if (san.startsWith('O-O')) return 'castling'
  return `${NAMES[piece]} ${captured ? 'takes' : 'to'} ${to}`
}

/** Like "Their knight just moved to c4." They already moved, so look at where it landed. */
export function theirMoveInWords(position: string, move: string | null): string {
  const landed = move?.slice(2, 4)
  const piece = landed && new Chess(position).get(landed as never)
  return piece ? `Their ${NAMES[piece.type]} just moved to ${landed}.` : 'You move first.'
}

/** The same for either side, like "You just moved your knight to e5." */
export function moveJustPlayed(position: string, move: string, me: 'white' | 'black'): string {
  const landed = move.slice(2, 4)
  const piece = new Chess(position).get(landed as never)
  if (!piece || piece.color !== me[0]) return theirMoveInWords(position, move)
  return `You just moved your ${NAMES[piece.type]} to ${landed}.`
}

/** Like "you moved your queen to d4", for what I did in the real game. */
export function myMoveInWords(position: string, move: string): string {
  const { piece, to, captured, san } = play(position, move)
  if (san.startsWith('O-O')) return 'you castled'
  return captured
    ? `you took on ${to} with your ${NAMES[piece]}`
    : `you moved your ${NAMES[piece]} to ${to}`
}

/** A nudge after a wrong try. First what that move did to me, if there is something to say. */
export function afterWrongTry(problem: string | null): string {
  return problem
    ? `${problem} What else can you check, capture or threaten?`
    : 'What can you check, capture or threaten?'
}

/** Like "Sunday", or "December 27" if it was more than 6 days ago. */
export function dayInWords(date: string, now = new Date()): string {
  const day = new Date(date)
  const daysAgo = (now.getTime() - day.getTime()) / 86_400_000
  return daysAgo < 6
    ? day.toLocaleDateString('en-US', { weekday: 'long' })
    : day.toLocaleDateString('en-US', { month: 'long', day: 'numeric' })
}

function play(position: string, move: string) {
  return new Chess(position).move({
    from: move.slice(0, 2),
    to: move.slice(2, 4),
    promotion: move[4],
  })
}
