// Everything the page can ask the server. The server decides what is right, never the page.

export interface Bug {
  id: number
  kind: 'worst move' | 'missed checkmate'
  position: string
  played_on: string
  their_move: string | null
  my_move: string
  times_solved: number
  times_to_fix: number
  /** I fixed this one a while ago. Did it stick? */
  is_check: boolean
  can_show_me: boolean
}

export interface NextBug {
  bug: Bug | null
  games_processing: number
}

/** Why a move was good or bad, and what to point at on the board while I read it. */
export interface Why {
  reason: string
  /** From and to, like "d8f8". */
  arrows: string[]
}

/** The reasons for my old move and every good one. Null if the server is still working on it. */
export type Reasons = Record<string, Why> | null

export interface Answer {
  good: boolean
  best: boolean
  good_moves: string[] | null
  /** What a wrong move does to me, if that's easy to see. */
  problem: string | null
  why: Reasons
  times_solved: number
  can_show_me: boolean
}

/** One part of a game: the start, the middle or the end. */
export interface Part {
  name: string
  first_move: number
  /** How many of my games got this far. */
  games: number
  mistakes: number
  /** My time on this part, for each game that got here. */
  seconds: number
}

export interface Insights {
  games: number
  lost: number
  lost_on_time: number
  games_for_clock: number
  games_for_mistakes: number
  parts: Part[]
}

/** One rated game, with my rating after it. */
export interface RatedGame {
  played_on: string
  color: 'white' | 'black'
  rating: number
  result: 'won' | 'lost' | 'drew'
  how: string
}

export interface Stats {
  /** Like "rapid". Each kind of game has its own rating. */
  kind: string | null
  games: RatedGame[]
}

/** How many games, and how many of them I won. */
export interface Wins {
  games: number
  won: number
}

/** My games since my first warm-up, with one right before and without. */
export interface WarmUps {
  warm_ups: number
  with_one: Wins
  without_one: Wins
}

/** A puzzle from Lichess. It starts with their move, and then I have to answer. */
export interface Puzzle {
  id: string
  /** Right before their move. */
  position: string
  their_move: string
  moves_to_find: number
  /** I missed this one a few days ago. */
  seen_before: boolean
  level: number
}

export interface PuzzleAnswer {
  good: boolean
  done: boolean
  /** What they play next, if there is more to find. */
  reply: string | null
  /** What a wrong move does to me, if that's easy to see. */
  problem: string | null
  /** Why each of my moves works, in order. Null until I'm done. */
  why: Why[] | null
  /** What kind of puzzle it was, like "fork". Null until I'm done. */
  themes: string[] | null
  first_try: boolean | null
  level: number
  /** In a lesson: how many of its puzzles I got right on the first try. */
  found: number | null
}

export const getNextPuzzle = (lesson?: string) =>
  ask<{ puzzle: Puzzle | null }>(`/puzzles/next${lesson ? `?lesson=${lesson}` : ''}`)

/** Send all my moves so far. The last one is new. */
export const tryPuzzle = (puzzle: Puzzle, moves: string[], lesson?: string) =>
  ask<PuzzleAnswer>(`/puzzles/${puzzle.id}/moves`, { moves, lesson })

export const showPuzzle = (puzzle: Puzzle) =>
  ask<{ moves: string[]; themes: string[]; why: Why[] }>(`/puzzles/${puzzle.id}/show-me`, {})

/** A lesson in the list, and how far I am. */
export interface LessonRow {
  id: string
  name: string
  found: number
  to_find: number
}

/** One idea, shown on a few boards. After that come its puzzles. */
export interface Lesson extends LessonRow {
  /** One short line to think about during the puzzles. */
  remember: string
  cards: LessonCard[]
}

export interface LessonCard {
  title: string
  words: string
  position: string
  last_move: string | null
  arrows: string[]
  /** On some boards I have to play this move myself. */
  find: string | null
  /** What to say when I play something else. */
  hint: string
}

export const getLessons = () => ask<{ lessons: LessonRow[]; level: number }>('/lessons')

export const getLesson = (id: string) => ask<Lesson>(`/lessons/${id}`)

/** A board where something is in danger. It says how many pieces, but not which ones. */
export interface DangerBoard {
  position: string
  last_move: string
  me: 'white' | 'black'
  to_find: number
}

/** What the server says about a piece I tapped. */
export interface TapAnswer {
  /** False for pawns and kings. Those don't count here, not even as a wrong tap. */
  counts: boolean
  good: boolean
  reason: string | null
  arrows: string[]
}

export const getDangerBoard = () => ask<{ board: DangerBoard | null }>('/danger/next')

export const tapPiece = ({ position, me }: DangerBoard, square: string) =>
  ask<TapAnswer>('/danger/taps', { position, me, square })

export const showDanger = ({ position, me }: DangerBoard) =>
  ask<{ pieces: (Why & { square: string })[] }>('/danger/show-me', { position, me })

/** One game in my list. */
export interface Game {
  id: string
  played_on: string
  color: 'white' | 'black'
  result: 'won' | 'lost' | 'drew'
  /** Like "your time ran out". */
  how: string
  status: 'waiting' | 'checking' | 'done' | 'failed'
  mistakes: number
}

/** A game with everything that is worth another look. */
export interface Review extends Omit<Game, 'status'> {
  /** My chance of winning after every move, in percent. The first one is before anyone moved. */
  chances: number[]
  my_moves: number
  moments: Moment[]
}

/** One move of mine where something happened. */
export interface Moment extends Why {
  kind: 'mistake' | 'missed chance' | 'missed checkmate' | 'caught'
  /** Counts every turn by itself, so ply 5 is white's move 3. */
  ply: number
  /** Right before my move. */
  position: string
  their_move: string | null
  move: string
  /** What I should have played. Null for a good move, and for a bug I still have to solve. */
  better: (Why & { move: string }) | null
  bug: { id: number; solved: boolean } | null
}

export const getGames = () => ask<{ games: Game[] }>('/games')

/** Ask Chess.com for new games right now. */
export const checkForNewGames = () => ask<{ new: number }>('/games/check', {})

export const getReview = (id: string) => ask<Review>(`/games/${id}`)

export const getStats = () => ask<Stats>('/stats')

export const getInsights = () => ask<Insights>('/insights')

export const getBug = (id: number) => ask<NextBug>(`/bugs/${id}`)

/** One I already fixed, for the warm-up. */
export const getFixedBug = () => ask<NextBug>('/bugs/warm-up')

/** Save that I finished a warm-up. */
export const finishWarmUp = () => ask<WarmUps>('/warm-ups', {})

export const getNextBug = () => ask<NextBug>('/bugs/next')

/** How many bugs I fixed so far. The picture grows with this. */
export const getFixed = () => ask<{ count: number }>('/bugs/fixed')

export const tryMove = (bug: Bug, move: string) =>
  ask<Answer>(`/bugs/${bug.id}/solves`, { move })

export const showMe = (bug: Bug) =>
  ask<{ good_moves: string[]; why: Reasons }>(`/bugs/${bug.id}/show-me`, {})

/** The name of the look I picked last on any device. Null if I never picked one. */
export const getLook = () => ask<{ look: string | null }>('/look')

export const putLook = (look: string) => ask('/look', { look }, 'PUT')

/** Ask with GET, or with POST if there is something to send. */
async function ask<T>(address: string, send?: object, method = 'POST'): Promise<T> {
  const answer = await fetch(
    address,
    send && {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(send),
    },
  )
  if (!answer.ok) throw new Error(`The server said ${answer.status}`)
  return answer.json()
}
