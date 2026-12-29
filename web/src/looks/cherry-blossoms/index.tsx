import '@fontsource/gabarito/latin-400.css'
import '@fontsource/gabarito/latin-500.css'
import '@fontsource/gabarito/latin-600.css'
import './style.css'

import type { Look } from '..'
import { Blossoms } from './Blossoms'
import { Flowers } from './Flowers'

export const cherryBlossoms: Look = {
  name: 'Cherry blossoms',
  className: 'cherry-blossoms',
  sky: '#170e17',
  Picture: Blossoms,
  Progress: Flowers,
  pageChange: { leave: 300, arrive: 450 },
  progressWords: (solved, total) => {
    const left = total - solved
    if (left === 0) return 'A new flower on your branch'
    return `${left} ${left === 1 ? 'day' : 'days'} until it blooms`
  },
}
