import '@fontsource/fredoka/latin-400.css'
import '@fontsource/fredoka/latin-500.css'
import '@fontsource/fredoka/latin-600.css'
import './style.css'

import type { Look } from '..'
import { Orbit } from './Orbit'
import { Space } from './Space'

export const planets: Look = {
  name: 'Planets',
  className: 'planets',
  sky: '#060d12',
  Picture: Space,
  Progress: Orbit,
  pageChange: { leave: 260, arrive: 420 },
  words: {
    daysLeft: (days) => `${days} to a new moon`,
    fixed: 'A new moon for your planet.',
    check: 'Find it, keep your moon',
    lost: 'That moon drifted off. Fix this bug again to bring it back.',
  },
}
