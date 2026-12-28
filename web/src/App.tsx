import { useEffect, useState } from 'react'

import { FixBugs } from './FixBugs'
import { MyGames } from './MyGames'

/** Two pages: fix a bug, or see how my games are going. */
export function App() {
  return useAddress() === '#games' ? <MyGames /> : <FixBugs />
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
