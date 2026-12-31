import { type ReactNode, useCallback, useEffect, useState } from 'react'

import { finishWarmUp, type WarmUps, type Wins } from './api'
import { Page } from './Page'

/** The end of a warm-up. It saves it, and shows how my games go with and without one. */
export function WarmedUp({ children }: { children: ReactNode }) {
  const [saved, setSaved] = useState<WarmUps | null>(null)
  const [noServer, setNoServer] = useState(false)

  const save = useCallback(async () => {
    try {
      setSaved(await finishWarmUp())
      setNoServer(false)
    } catch {
      setNoServer(true)
    }
  }, [])
  useEffect(() => {
    void save()
  }, [save])

  return (
    <Page
      title="You’re warmed up. Go play."
      detail={
        noServer
          ? 'Your server didn’t answer, so this warm-up isn’t saved yet.'
          : 'Before each move, look at every check, and at what they can take.'
      }
      actions={
        <div className="buttons">
          {noServer ? (
            <button className="quiet" onClick={save}>
              Save it
            </button>
          ) : (
            children
          )}
          <button onClick={() => window.open('https://www.chess.com/play/online')}>Chess.com</button>
        </div>
      }
    >
      {/* Only the counts. It takes a lot more games before they mean something. */}
      <table className="warm-ups">
        {saved && (
          <tbody>
            <tr>
              <td>Warm-ups so far</td>
              <td>{saved.warm_ups}</td>
            </tr>
            <tr>
              <td>Games right after one</td>
              <td>{inWords(saved.with_one)}</td>
            </tr>
            <tr>
              <td>Games without one</td>
              <td>{inWords(saved.without_one)}</td>
            </tr>
          </tbody>
        )}
      </table>
    </Page>
  )
}

const inWords = ({ games, won }: Wins) => (games === 0 ? 'none yet' : `won ${won} of ${games}`)
