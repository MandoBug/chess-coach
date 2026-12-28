// My rating and results, in words and in places on the chart.

import type { RatedGame, Stats } from './api'

/** Chess.com moves a new player's rating a lot, so one game says very little at first. */
const STILL_NEW = 20

export function ratingInWords(stats: Stats | null, noServer: boolean) {
  if (noServer) return { title: 'Can’t reach your server.', detail: 'Is Tailscale on?' }
  if (!stats) return { title: 'Looking at your games.', detail: '' }

  const { games } = stats
  if (games.length === 0) {
    return { title: 'No games yet.', detail: 'Play a rated one on Chess.com and come back.' }
  }
  return {
    title: `Your ${stats.kind} rating is ${games.at(-1)!.rating}.`,
    detail: [
      changeInWords(games),
      games.length < STILL_NEW && 'New ratings jump around a lot, so watch the line and not one game.',
    ]
      .filter(Boolean)
      .join(' '),
  }
}

function changeInWords(games: RatedGame[]) {
  if (games.length === 1) return 'That’s after 1 game.'
  const change = games.at(-1)!.rating - games[0].rating
  if (change === 0) return 'The same as after your first game.'
  return `${change > 0 ? 'Up' : 'Down'} ${Math.abs(change)} since your first game.`
}

/** "You won 4, lost 2 and drew 1." */
export function recordInWords(games: RatedGame[]) {
  if (games.length === 0) return ''
  const count = (result: RatedGame['result']) => games.filter((game) => game.result === result).length
  const draws = count('drew')
  return draws
    ? `You won ${count('won')}, lost ${count('lost')} and drew ${draws}.`
    : `You won ${count('won')} and lost ${count('lost')}.`
}

/** How much each game changed my rating. The first one has nothing to compare to. */
export function changes(games: RatedGame[]): (number | null)[] {
  return games.map((game, i) => (i === 0 ? null : game.rating - games[i - 1].rating))
}

/** +91, or -12 with a real minus sign. */
export function withSign(change: number) {
  if (change === 0) return '0'
  return change > 0 ? `+${change}` : `−${-change}`
}

export const day = (playedOn: string) =>
  new Date(playedOn).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })

/** Round numbers for the side of the chart, with every rating between the first and last one. */
export function ratingScale(ratings: number[]): number[] {
  const lowest = Math.min(...ratings)
  const highest = Math.max(...ratings)
  const step = [20, 50, 100, 200, 500, 1000].find((size) => highest - lowest <= size * 3) ?? 1000
  const bottom = Math.floor(lowest / step) * step
  const lines = [bottom]
  while (lines.at(-1)! < highest || lines.length < 3) lines.push(lines.at(-1)! + step)
  return lines
}
