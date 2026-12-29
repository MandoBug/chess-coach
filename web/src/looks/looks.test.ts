import { expect, test } from 'vitest'

import { inTens } from './inTens'

const styles = import.meta.glob<string>('../**/*.css', {
  eager: true,
  query: '?raw',
  import: 'default',
})

// The whole page shares these names. Two looks both had a "fall", so the water fell like petals.
test('every motion has its own name', () => {
  const names = Object.values(styles).flatMap((style) => style.match(/@keyframes [\w-]+/g) ?? [])
  expect(names.length).toBeGreaterThan(0)
  expect(names).toEqual([...new Set(names)])
})

test('the 10th fixed bug finishes a picture, and the 11th starts the next one', () => {
  expect(inTens(0)).toEqual({ done: 0, now: 0 })
  expect(inTens(10)).toEqual({ done: 0, now: 10 })
  expect(inTens(11)).toEqual({ done: 1, now: 1 })
  expect(inTens(30)).toEqual({ done: 2, now: 10 })
})
