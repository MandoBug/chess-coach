import { useState } from 'react'

import { FindTheMove } from './FindTheMove'
import type { Look } from './looks'
import { SpotTheDanger } from './SpotTheDanger'

/** Two kinds of practice on one page. The one I leave is only hidden, so I can come back to it. */
export function Puzzles({ open, look }: { open: boolean; look: Look }) {
  const [danger, setDanger] = useState(false)
  const flip = (name: string) => (
    <button className="quiet" onClick={() => setDanger(!danger)}>
      {name}
    </button>
  )
  return (
    <>
      <div className="content" hidden={danger}>
        <FindTheMove open={open && !danger} look={look}>
          {flip('Spot danger')}
        </FindTheMove>
      </div>
      <div className="content" hidden={!danger}>
        <SpotTheDanger open={open && danger} look={look}>
          {flip('Find moves')}
        </SpotTheDanger>
      </div>
    </>
  )
}
