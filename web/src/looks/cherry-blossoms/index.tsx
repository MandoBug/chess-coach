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
  words: {
    daysLeft: (days) => `${days} until it blooms`,
    fixed: 'A new flower on your branch.',
    check: 'Find it, keep your flower',
    lost: 'That flower closed. Fix this bug again to open it.',
  },
}
