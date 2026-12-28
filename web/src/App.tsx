import { useEffect, useState } from 'react'

import { FixBugs } from './FixBugs'
import { MyGames } from './MyGames'
import { MyStats } from './MyStats'

/** Three pages: fix a bug, see where I slip up, or see how I'm doing. */
export function App() {
  switch (useAddress()) {
    case '#games':
      return <MyGames />
    case '#stats':
      return <MyStats />
    default:
      return <FixBugs />
  }
}

/** The part of the address after the #, so the back button and reload both work. */
function useAddress() {
  const [address, setAddress] = useState(window.location.hash)
  useEffect(() => {
    const update = () => setAddress(window.location.hash)
    window.addEventListener('hashchange', update)
    return () => window.removeEventListener('hashchange', update)
  }, [])
  return address
}
