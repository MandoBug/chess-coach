import '@fontsource/pixelify-sans/latin-400.css'
import '@fontsource/pixelify-sans/latin-500.css'
import '@fontsource/pixelify-sans/latin-600.css'
import './style.css'

import type { Look } from '..'
import { Blocks } from './Blocks'
import { Island } from './Island'

export const blockWorld: Look = {
  name: 'Block world',
  className: 'block-world',
  sky: '#17273b',
  Picture: Island,
  Progress: Blocks,
  pageChange: { leave: 180, arrive: 320 },
  words: {
    daysLeft: (days) => `${days} to a new ring`,
    fixed: 'A new ring for your tower.',
    check: 'Find it, keep your ring',
    lost: 'That ring came loose. Fix this bug again to put it back.',
  },
}
