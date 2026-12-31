import { getLessons } from './api'
import { Page } from './Page'
import { useAnswer } from './useAnswer'

/** What I can pick here: 'warm-up', 'puzzles', 'danger', or the id of a lesson. */
export type Practice = string

interface Props {
  open: boolean
  onPick: (practice: Practice) => void
}

/** Everything I can practice, with how far I am. */
export function PracticeMenu({ open, onPick }: Props) {
  const { answer, noServer, askAgain } = useAnswer(getLessons, open)
  const lessons = answer?.lessons ?? []
  const rows = [
    { id: 'warm-up', name: 'Warm up', note: 'before a game' },
    { id: 'puzzles', name: 'Puzzles', note: answer ? `level ${answer.level}` : '' },
    { id: 'danger', name: 'Spot the danger', note: '' },
    ...lessons.map(({ id, name, found, to_find }) => ({
      id,
      name,
      note: found < to_find ? `${found} of ${to_find}` : 'done',
    })),
  ]

  return (
    <Page
      title="What do you want to practice?"
      detail="A lesson is one idea on a few boards, and then 5 puzzles that use it."
      actions={noServer && <button onClick={askAgain}>Try again</button>}
    >
      <ul className="practice">
        {rows.map(({ id, name, note }) => (
          <li key={id}>
            <button onClick={() => onPick(id)}>
              {name}
              <span>{note}</span>
            </button>
          </li>
        ))}
      </ul>
    </Page>
  )
}
