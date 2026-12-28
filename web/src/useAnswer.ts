import { useCallback, useEffect, useState } from 'react'

/**
 * Ask the server something for a page, and keep the last answer on the screen meanwhile.
 * It asks when the app starts, so the answer is there before I look, then on every visit.
 */
export function useAnswer<T>(ask: () => Promise<T>, open: boolean) {
  const [answer, setAnswer] = useState<T | null>(null)
  const [noServer, setNoServer] = useState(false)

  const askAgain = useCallback(async () => {
    try {
      setAnswer(await ask())
      setNoServer(false)
    } catch {
      setNoServer(true)
    }
  }, [ask])

  useEffect(() => {
    void askAgain()
  }, [open, askAgain])

  return { answer, noServer, askAgain }
}
