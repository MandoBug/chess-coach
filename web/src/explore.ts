// Playing on from a bug, moving both sides. None of this goes to the server.

import { Chess, type Color, type Square } from 'chess.js'

/** Where the pieces are after some moves, like ["f3h2", "f1e2"]. */
export function positionAfter(position: string, moves: string[]): string {
  const game = new Chess(position)
  for (const move of moves) {
    game.move({ from: move.slice(0, 2), to: move.slice(2, 4), promotion: move[4] })
  }
  return game.fen()
}

export const hasPiece = (position: string, square: string) =>
  new Chess(position).get(square as Square) !== undefined

export const whoseTurn = (position: string): Color => new Chess(position).turn()

export const PLAYING_AROUND = 'You move both sides now. Nothing here is saved.'

/** One short line about where the game is now. */
export function gameInWords(position: string, mySide: Color): string {
  const game = new Chess(position)
  const myTurn = game.turn() === mySide
  if (game.isCheckmate()) return myTurn ? 'Checkmate. They win.' : 'Checkmate. You win.'
  if (game.isDraw()) return 'It’s a draw.'
  if (game.inCheck()) return myTurn ? 'Your king is in check.' : 'Their king is in check.'
  return myTurn ? 'Your move.' : 'Their move.'
}
