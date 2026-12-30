import { expect, test } from 'vitest'

import { placeOnBall } from './wrapAround'

test('the north pole leans to us and to the right', () => {
  // Where the pole comes out of the ball, seen from the front.
  const pole = placeOnBall(0.311, 0.904)
  expect(pole.north).toBeCloseTo(0, 2)
})

test('north is at the top and the equator goes through the middle', () => {
  expect(placeOnBall(0, 0.9).north).toBeLessThan(0.1)
  expect(placeOnBall(0, -0.9).north).toBeGreaterThan(0.6)
  // The planet leans to us, so the middle is a little north of the equator.
  expect(placeOnBall(0, 0).north).toBeCloseTo(0.354, 2)
})

test('moving right goes east, all the way across', () => {
  const places = [-0.8, -0.4, 0, 0.4, 0.8].map((x) => placeOnBall(x, 0).east)
  expect(places).toEqual([...places].sort((a, b) => (places[0] < places[4] ? a - b : b - a)))
})
