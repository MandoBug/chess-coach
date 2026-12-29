import '@lichess-org/chessground/assets/chessground.base.css'

import { Chessground } from '@lichess-org/chessground'
import type { Api } from '@lichess-org/chessground/api'
import type { Key } from '@lichess-org/chessground/types'
import { Chess, type Color } from 'chess.js'
import { useEffect, useId, useRef } from 'react'

interface Props {
  position: string
  /** The side at the bottom of the board. */
  mySide: Color
  lastMove: string | null
  /** From and to, like "d8f8". Only for once I'm allowed to see them. */
  arrows?: string[]
  /** False while the server is thinking, or when the bug is done. */
  canMove: boolean
  /** Goes up by one to put the pieces back after a wrong move. */
  resets: number
  onMove?: (move: string) => void
  /** For when I tap pieces and don't move them. */
  onTap?: (square: string) => void
  /** Squares that stand out, and how, like { e5: 'found' }. The styles are in layout.css. */
  marks?: Record<string, string>
}

const NO_MARKS = {}

/** The board only shows what I want to do. It never decides if a move was right. */
export function Board({
  position,
  mySide,
  lastMove,
  arrows = [],
  canMove,
  resets,
  onMove,
  onTap,
  marks = NO_MARKS,
}: Props) {
  const element = useRef<HTMLDivElement>(null)
  const board = useRef<Api>(null)
  const id = useId()

  // Make the board once, and take it down when the page goes away.
  useEffect(() => {
    board.current = Chessground(element.current!, {
      animation: { duration: 200 },
      draggable: { showGhost: true },
      drawable: { enabled: false },
      premovable: { enabled: false },
    })
    // The tip of an arrow has a name, and the whole page shares those names. If two boards used
    // the same one, the browser could look for the tip on a hidden board and draw no tip at all.
    const { brushes } = board.current.state.drawable
    brushes.arrow = { ...brushes.yellow, key: `arrow${id}` }
    return () => board.current?.destroy()
  }, [id])

  // Put the pieces where they belong, or back after a wrong move.
  useEffect(() => {
    const game = new Chess(position)
    board.current?.set({
      fen: position,
      orientation: COLORS[mySide],
      turnColor: COLORS[game.turn()],
      check: game.inCheck(),
      lastMove: lastMove ? squares(lastMove) : undefined,
    })
  }, [position, mySide, lastMove, resets])

  // Let me move whichever side's turn it is, but only when I'm allowed to.
  useEffect(() => {
    board.current?.set({
      movable: {
        free: false,
        color: canMove ? COLORS[new Chess(position).turn()] : undefined,
        dests: possibleMoves(position),
        events: { after: (from, to) => onMove?.(withPromotion(position, from, to)) },
      },
    })
  }, [position, canMove, onMove, resets])

  useEffect(() => {
    board.current?.set({ events: { select: onTap } })
  }, [onTap])

  useEffect(() => {
    const custom = new Map(Object.entries(marks)) as Map<Key, string>
    board.current?.set({ highlight: { custom } })
  }, [marks, position])

  // As one string, so the same arrows don't get drawn again each time the page changes.
  const pointing = arrows.join(' ')
  useEffect(() => {
    const all = pointing.split(' ').filter(Boolean).map(squares)
    // One arrow can be bold. With more, they get thin so I can still see the pieces.
    const modifiers = { lineWidth: all.length > 1 ? 7 : 10 }
    board.current?.setAutoShapes(
      all.map(([orig, dest]) => ({ orig, dest, brush: 'arrow', modifiers })),
    )
  }, [pointing, position])

  return <div className="board" ref={element} />
}

const COLORS = { w: 'white', b: 'black' } as const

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
