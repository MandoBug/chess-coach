import { useCallback, useEffect, useState } from 'react'

import { checkForNewGames } from './api'

/** What the button says while I wait, and right after. */
type Looking = 'New game?' | 'Looking' | 'Nothing new' | 'No answer'

/** How long an answer stays on the button. */
const READ_IT = 3000

/** Ask Chess.com for new games when I open the page, and whenever I press the button. */
export function useNewGames(open: boolean, onFound: () => void) {
  const [looking, setLooking] = useState<Looking>('New game?')

  const lookForNewGames = useCallback(async () => {
    setLooking('Looking')
    try {
      const { new: found } = await checkForNewGames()
      if (found) onFound()
      setLooking(found ? 'New game?' : 'Nothing new')
    } catch {
      setLooking('No answer')
    }
  }, [onFound])

  useEffect(() => {
    if (open) void lookForNewGames()
  }, [open, lookForNewGames])

  useEffect(() => {
    if (looking !== 'Nothing new' && looking !== 'No answer') return
    const timer = setTimeout(() => setLooking('New game?'), READ_IT)
    return () => clearTimeout(timer)
  }, [looking])

  return { looking, lookForNewGames }
}
