import { expect, test } from 'vitest'

import { looks } from './looks'
import { nextTo } from './useLook'

test('the wheel goes all the way around, both ways', () => {
  expect(nextTo(looks[0], 'right')).toBe(looks[1])
  expect(nextTo(looks.at(-1)!, 'right')).toBe(looks[0])
  expect(nextTo(looks[0], 'left')).toBe(looks.at(-1))
})
