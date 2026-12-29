// What the review of a game says, in plain words.

import type { Game, Moment, Review } from './api'
import { gameInWords, PLAYING_AROUND, positionAfter, whoseTurn } from './explore'
import { moveInWords } from './words'

/** The words for a whole game: how it went, how it ended, and where it turned. */
export function gameStory(game: Game, review: Review | null) {
  if (game.status === 'failed') {
    return { title: 'This game didn’t work.', detail: 'Stockfish tried it 3 times and gave up.' }
  }
  if (game.status !== 'done') {
    return {
      title: 'Checking this game.',
      detail: 'Stockfish is going through every move. It takes about a minute.',
    }
  }
  if (!review) return { title: 'Opening this game.', detail: '' }

  if (review.my_moves === 0) {
    return { title: 'Nobody really played.', detail: `${howItEnded(review)} Nothing to look at here.` }
  }

  const caught = review.moments.filter((moment) => moment.kind === 'caught').length
  const good = review.my_moves - review.mistakes
  return {
    title: [mistakesInWords(review.mistakes), caught && `${count(caught, 'good catch', 'good catches')}.`]
      .filter(Boolean)
      .join(' '),
    detail: [
      howItEnded(review),
      `${good} of your ${review.my_moves} moves were fine.`,
      review.result === 'lost' && whereItTurned(review),
    ]
      .filter(Boolean)
      .join(' '),
  }
}

export const mistakesInWords = (mistakes: number) =>
  mistakes === 0 ? 'No mistakes.' : `${count(mistakes, 'mistake')}.`

/** Like "You lost on time." */
function howItEnded({ result, how }: Pick<Game, 'result' | 'how'>) {
  if (how === 'agreed to a draw') return 'You both agreed to a draw.'
  if (result === 'drew') return `It was a draw: ${how}.`
  if (how === 'checkmate') return `You ${result} by checkmate.`
  if (how.includes('time ran out')) return `You ${result} on time.`
  return `You ${result} because ${how}.`
}

/** The move that took me from winning to losing. If there were a few, the one that cost the most. */
export function whereItTurned({ chances, moments }: Review) {
  const drop = ({ ply }: Moment) => chances[ply - 1] - chances[ply]
  const turns = moments.filter(({ ply }) => chances[ply - 1] >= 50 && chances[ply] < 50)
  if (!turns.length) return ''
  const biggest = turns.reduce((most, moment) => (drop(moment) > drop(most) ? moment : most))
  return `It turned on move ${moveNumber(biggest.ply)}.`
}

const KINDS: Record<Moment['kind'], string> = {
  mistake: 'Mistake',
  'missed chance': 'Missed chance',
  'missed checkmate': 'Missed checkmate',
  caught: 'Good catch',
}

/** What I did, or what I should have done. */
export function momentInWords(moment: Moment, showBetter: boolean) {
  const { better, move, kind, position, ply, reason } = moment
  if (showBetter && better) {
    return { title: `Better: ${moveInWords(position, better.move)}.`, detail: better.reason }
  }
  return {
    title: `${KINDS[kind]}: ${moveInWords(position, move)}.`,
    detail: `Move ${moveNumber(ply)}. ${reason}`,
  }
}

/** Once I start moving the pieces myself. */
export function playingAround(moment: Moment, moves: string[]) {
  const now = positionAfter(moment.position, moves)
  return { title: gameInWords(now, whoseTurn(moment.position)), detail: PLAYING_AROUND }
}

/** Chess counts one move for both sides together, so turns 5 and 6 are both move 3. */
export const moveNumber = (ply: number) => Math.ceil(ply / 2)

const count = (many: number, one: string, more = `${one}s`) => `${many} ${many === 1 ? one : more}`
