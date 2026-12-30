// Wraps the flat picture of the clouds around a ball, one pixel at a time.

/** How far the planet leans to us, and to the side. The ring was drawn with the same numbers. */
const TO_US = (17 * Math.PI) / 180
const TO_THE_SIDE = (-19 * Math.PI) / 180

/**
 * Work out once which part of the map every pixel of the ball shows.
 * After that, turning the planet is only sliding along the map.
 */
export function wrapAround(map: HTMLImageElement, screen: CanvasRenderingContext2D, size: number) {
  const { colors, width, height } = readColors(map)
  const ball = screen.createImageData(size, size)
  const radius = size / 2

  const pixels: number[] = []
  const across: number[] = []
  const rows: number[] = []
  for (let line = 0; line < size; line++) {
    for (let column = 0; column < size; column++) {
      // From -1 to 1, with the middle of the ball at 0.
      const x = (column + 0.5 - radius) / radius
      const y = (radius - line - 0.5) / radius
      const away = Math.hypot(x, y)
      if (away >= 1) continue

      const { east, north } = placeOnBall(x, y)
      const pixel = (line * size + column) * 4
      pixels.push(pixel)
      across.push(Math.floor(east * width))
      rows.push(Math.min(height - 1, Math.floor(north * height)) * width)
      // The last pixel at the edge is half see-through, so the ball looks round.
      ball.data[pixel + 3] = Math.min(1, (1 - away) * radius) * 255
    }
  }

  let shown = -1
  /** Draw it after part of a turn, from 0 to 1. Most of the time nothing moved yet, so it's free. */
  return (turned: number) => {
    const slide = Math.floor(turned * width)
    if (slide === shown) return
    shown = slide
    for (let i = 0; i < pixels.length; i++) {
      const from = (rows[i] + ((across[i] + slide) % width)) * 4
      ball.data[pixels[i]] = colors[from]
      ball.data[pixels[i] + 1] = colors[from + 1]
      ball.data[pixels[i] + 2] = colors[from + 2]
    }
    screen.putImageData(ball, 0, 0)
  }
}

/** Where a pixel is on the ball: how far around, and how far from the north pole. Both 0 to 1. */
export function placeOnBall(x: number, y: number) {
  const z = Math.sqrt(Math.max(0, 1 - x * x - y * y))
  // The line from the south pole to the north pole.
  const pole = [
    -Math.sin(TO_THE_SIDE) * Math.cos(TO_US),
    Math.cos(TO_THE_SIDE) * Math.cos(TO_US),
    Math.sin(TO_US),
  ]
  // Two directions along the equator, a quarter turn from each other.
  const long = Math.hypot(pole[0], pole[1])
  const right = [-pole[1] / long, pole[0] / long, 0]
  const front = [
    pole[1] * right[2] - pole[2] * right[1],
    pole[2] * right[0] - pole[0] * right[2],
    pole[0] * right[1] - pole[1] * right[0],
  ]
  const along = ([a, b, c]: number[]) => x * a + y * b + z * c
  return {
    east: (Math.atan2(along(front), along(right)) / Math.PI + 1) / 2,
    north: (1 - along(pole)) / 2,
  }
}

function readColors(map: HTMLImageElement) {
  const { naturalWidth: width, naturalHeight: height } = map
  const canvas = new OffscreenCanvas(width, height)
  const context = canvas.getContext('2d')!
  context.drawImage(map, 0, 0)
  return { colors: context.getImageData(0, 0, width, height).data, width, height }
}
