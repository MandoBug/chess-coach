import '@lichess-org/chessground/assets/chessground.base.css'

import { Chessground } from '@lichess-org/chessground'
import type { Api } from '@lichess-org/chessground/api'
import type { Key } from '@lichess-org/chessground/types'
import { Chess } from 'chess.js'
import { useEffect, useRef } from 'react'

interface Props {
  position: string
  lastMove: string | null
  /** A move to point at with an arrow, once I am allowed to see it. */
  arrow: string | null
  /** False while the server is thinking, or when the bug is done. */
  canMove: boolean
  /** Goes up by one to put the pieces back after a wrong move. */
  resets: number
  onMove: (move: string) => void
}

/** The board only shows what I want to do. It never decides if a move was right. */
export function Board({ position, lastMove, arrow, canMove, resets, onMove }: Props) {
  const element = useRef<HTMLDivElement>(null)
  const board = useRef<Api>(null)

  // Make the board once, and take it down when the page goes away.
  useEffect(() => {
    board.current = Chessground(element.current!, {
      animation: { duration: 200 },
      draggable: { showGhost: true },
      drawable: { enabled: false },
      premovable: { enabled: false },
    })
    return () => board.current?.destroy()
  }, [])

  // Put the pieces where they belong for a new bug, or back after a wrong move.
  useEffect(() => {
    const color = new Chess(position).turn() === 'w' ? 'white' : 'black'
    board.current?.set({
      fen: position,
      orientation: color,
      turnColor: color,
      lastMove: lastMove ? squares(lastMove) : undefined,
    })
  }, [position, lastMove, resets])

  // Let me move only when it is my turn to try.
  useEffect(() => {
    const color = new Chess(position).turn() === 'w' ? 'white' : 'black'
    board.current?.set({
      movable: {
        free: false,
        color: canMove ? color : undefined,
        dests: possibleMoves(position),
        events: { after: (from, to) => onMove(withPromotion(position, from, to)) },
      },
    })
  }, [position, canMove, onMove, resets])

  useEffect(() => {
    const [from, to] = arrow ? squares(arrow) : []
    board.current?.setAutoShapes(from ? [{ orig: from, dest: to, brush: 'yellow' }] : [])
  }, [arrow, position])

  return <div className="board" ref={element} />
}

const squares = (move: string) => [move.slice(0, 2), move.slice(2, 4)] as [Key, Key]

/** For each piece, the squares it can go to. */
function possibleMoves(position: string) {
  const moves = new Map<Key, Key[]>()
  for (const { from, to } of new Chess(position).moves({ verbose: true })) {
    moves.set(from, [...(moves.get(from) ?? []), to])
  }
  return moves
}

/** A pawn that reaches the end always becomes a queen here. */
function withPromotion(position: string, from: Key, to: Key) {
  const promotes = new Chess(position)
    .moves({ verbose: true })
    .some((move) => move.from === from && move.to === to && move.promotion)
  return from + to + (promotes ? 'q' : '')
}
