import { useEffect, useRef } from 'react'

import clouds from './clouds.webp'
import light from './light.webp'
import ringBack from './ring-back.webp'
import ringFront from './ring-front.webp'
import { wrapAround } from './wrapAround'

/** How many pixels the ball is wide. The style decides how big it looks. */
const SIZE = 380

/** 200 seconds for one full turn. Slow enough to never pull my eyes off the board. */
const ONE_TURN = 200_000

/** Half of the ring goes behind the ball and half goes in front. */
export function Planet() {
  const canvas = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    let frame = 0
    const still = matchMedia('(prefers-reduced-motion: reduce)')
    const map = new Image()
    map.src = clouds

    const start = () => {
      const context = canvas.current?.getContext('2d')
      if (!context) return
      const draw = wrapAround(map, context, SIZE)
      const turn = (now: number) => {
        draw(still.matches ? 0 : (now % ONE_TURN) / ONE_TURN)
        if (!still.matches) frame = requestAnimationFrame(turn)
      }
      turn(performance.now())
    }

    let gone = false
    map
      .decode()
      .then(() => !gone && start())
      .catch(() => {})
    return () => {
      gone = true
      cancelAnimationFrame(frame)
    }
  }, [])

  return (
    <div className="planet">
      <img src={ringBack} alt="" />
      <canvas ref={canvas} width={SIZE} height={SIZE} />
      <img className="light" src={light} alt="" />
      <img src={ringFront} alt="" />
    </div>
  )
}
