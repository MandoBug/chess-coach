// What my numbers mean, in words. It only makes a claim when there are enough games behind it.

import type { Insights, Part } from './api'

export function whatIsTrue(insights: Insights | null, noServer: boolean) {
  if (noServer) return { title: 'Can’t reach your server.', detail: 'Is Tailscale on?' }
  if (!insights) return { title: 'Looking at your games.', detail: '' }

  const { games, games_for_clock, games_for_bugs } = insights
  if (games === 0) return { title: 'No games yet.', detail: 'Play one on Chess.com and come back.' }

  const slow = slowest(insights)
  const risky = riskiest(insights)
  if (!slow) {
    return {
      title: 'Not enough games yet.',
      detail:
        `You have ${games}. These are real numbers, but they can still change a lot. ` +
        `Your clock needs ${games_for_clock} games and your bugs need ${games_for_bugs}.`,
    }
  }
  return {
    title: `The ${slow.name} takes the most time.`,
    detail: risky
      ? `Most bugs per game: the ${risky.name}. From ${games} games.`
      : `From ${games} games. Your bugs need ${games_for_bugs} before I trust them.`,
  }
}

/** The part that takes most of my clock, or nothing if it is too early to say. */
export function slowest({ games, games_for_clock, parts }: Insights): Part | null {
  if (games < games_for_clock) return null
  return biggest(enoughGames(parts, games_for_clock), (part) => part.seconds)
}

/** The part with the most bugs in each game that got there, or nothing if it is too early. */
export function riskiest({ games, games_for_clock, games_for_bugs, parts }: Insights): Part | null {
  if (games < games_for_bugs) return null
  return biggest(enoughGames(parts, games_for_clock), (part) => part.bugs / part.games)
}

/** Few games reach the end, so even with many games there can be too little to go on there. */
const enoughGames = (parts: Part[], needed: number) => parts.filter((part) => part.games >= needed)

function biggest(parts: Part[], size: (part: Part) => number): Part | null {
  return parts.reduce<Part | null>((most, part) => (!most || size(part) > size(most) ? part : most), null)
}

export function lossesInWords({ games, lost, lost_on_time }: Insights) {
  if (games === 0) return ''
  const losses = `You lost ${lost} of ${count(games)}`
  if (lost_on_time === 0) return `${losses}.`
  if (lost_on_time < lost) return `${losses}, ${lost_on_time} on time.`
  if (lost === 1) return `${losses}, on time.`
  return `${losses}, ${lost === 2 ? 'both' : 'all'} on time.`
}

export const gamesInWords = (part: Part) =>
  part.games === 0 ? 'no games got here' : `in ${count(part.games)}`

export const movesInWords = (part: Part, next?: Part) =>
  next ? `moves ${part.first_move} to ${next.first_move - 1}` : `move ${part.first_move} and on`

/** 212 seconds is 3:32. */
export const timeInWords = (seconds: number) =>
  `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`

const count = (games: number) => (games === 1 ? '1 game' : `${games} games`)
