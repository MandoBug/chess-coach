import { expect, test } from 'vitest'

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
