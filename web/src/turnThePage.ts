import { wantsLessMotion } from './motion'

export type Direction = 'left' | 'right'

/** The old look rolls off one side while the new one rolls in. layout.css says how. */
export function turnThePage(direction: Direction, change: () => void) {
  if (!document.startViewTransition || wantsLessMotion()) {
    change()
    return
  }
  document.documentElement.dataset.turn = direction
  const turn = document.startViewTransition(async () => {
    change()
    await everythingIsHere()
  })
  // A second click ends this turn early. That is fine.
  turn.ready.catch(() => {})
  keepClicksWorking(turn)
}

/**
 * During a turn, the browser gives every click to the page itself and not to the button under it.
 * So end the turn early, and then press what I clicked on.
 */
function keepClicksWorking(turn: ViewTransition) {
  const onClick = ({ target, clientX, clientY }: MouseEvent) => {
    if (target !== document.documentElement) return
    turn.skipTransition()
    const under = document.elementFromPoint(clientX, clientY)
    under?.closest<HTMLElement>('button, a')?.click()
  }
  document.addEventListener('click', onClick)
  void turn.finished.finally(() => document.removeEventListener('click', onClick))
}

/** Wait for the pictures and letters on the page, so nothing pops in halfway. */
export async function everythingIsHere() {
  const pieces = [...document.querySelectorAll('piece')].map(pictureOf)
  const pictures = [...document.images, ...pieces]
  await Promise.all(pictures.map((picture) => picture.decode().catch(() => {})))
  await document.fonts.ready
}

/** The pieces get their pictures from the look's style.css, so I have to ask for those by hand. */
function pictureOf(piece: Element) {
  const picture = new Image()
  picture.src = getComputedStyle(piece).backgroundImage.slice('url("'.length, -'")'.length)
  return picture
}
