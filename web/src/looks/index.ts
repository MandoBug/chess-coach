// A look is only the picture, the colors, the font, the pieces and the words about progress.
// To add one, make a folder like block-world and put it in this list. Nothing else changes.

import type { ComponentType } from 'react'

import type { PageChange } from '../usePageChange'
import { blockWorld } from './block-world'
import { cherryBlossoms } from './cherry-blossoms'
import { planets } from './planets'

export interface LookWords {
  /** Next to the progress, like "2 days to a new ring". */
  daysLeft: (days: string) => string
  /** What I get for a fixed bug. */
  fixed: string
  /** A week later, when the bug comes back to see if it stuck. */
  check: string
  /** What happens when it didn't. */
  lost: string
}

export interface Look {
  /** What I see between the arrows. */
  name: string
  /** The class on the page. The look's style.css only touches what is inside it. */
  className: string
  /** The color at the top of the picture, so the browser's own bar matches it. */
  sky: string
  /** The one picture that carries the look. It grows a little with every bug I fix. */
  Picture: ComponentType<{ fixed: number }>
  /** Draws how close a bug is to being fixed. */
  Progress: ComponentType<{ solved: number; total: number }>
  /** The words that go with it. */
  words: LookWords
  /** How long a page change takes. style.css says what .leaving and .arriving look like. */
  pageChange: PageChange
}

/** In the order they come around on the wheel. */
export const looks: Look[] = [blockWorld, cherryBlossoms, planets]
