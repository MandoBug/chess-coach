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
  can_show_me: boolean
}

export interface NextBug {
  bug: Bug | null
  games_processing: number
}

export interface Answer {
  good: boolean
  best: boolean
  good_moves: string[] | null
  times_solved: number
  can_show_me: boolean
}

/** One part of a game: the start, the middle or the end. */
export interface Part {
  name: string
  first_move: number
  /** How many of my games got this far. */
  games: number
  bugs: number
  /** My time on this part, for each game that got here. */
  seconds: number
}

export interface Insights {
  games: number
  lost: number
  lost_on_time: number
  games_for_clock: number
  games_for_bugs: number
  parts: Part[]
}

export const getInsights = () => ask<Insights>('/insights')

export const getNextBug = () => ask<NextBug>('/bugs/next')

export const tryMove = (bug: Bug, move: string) =>
  ask<Answer>(`/bugs/${bug.id}/solves`, { move })

export const showMe = (bug: Bug) =>
  ask<{ good_moves: string[] }>(`/bugs/${bug.id}/show-me`, {})

/** Ask with GET, or with POST if there is something to send. */
async function ask<T>(address: string, send?: object): Promise<T> {
  const answer = await fetch(
    address,
    send && {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(send),
    },
  )
  if (!answer.ok) throw new Error(`The server said ${answer.status}`)
  return answer.json()
}
