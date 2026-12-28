import '@fontsource/pixelify-sans/latin-400.css'
import '@fontsource/pixelify-sans/latin-500.css'
import '@fontsource/pixelify-sans/latin-600.css'
import './style.css'

import type { Look } from '..'
import { Blocks } from './Blocks'
import { Island } from './Island'

export const blockWorld: Look = {
  className: 'block-world',
  Picture: Island,
  Progress: Blocks,
  pageChange: { leave: 180, arrive: 320 },
  progressWords: (solved, total) => {
    const left = total - solved
    if (left === 0) return 'A new ring for your tower'
    return `${left} ${left === 1 ? 'day' : 'days'} to a new ring`
  },
}
