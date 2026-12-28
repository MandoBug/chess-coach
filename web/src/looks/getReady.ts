import type { Look } from '.'

/** Every picture of every look, and the address the browser gets it from. */
const PICTURES = import.meta.glob<string>('./*/**/*.{webp,svg}', {
  eager: true,
  query: '?url',
  import: 'default',
})

/** Download a look before I ask for it, so the wheel can turn right away. */
export function getReady(look: Look) {
  for (const [file, address] of Object.entries(PICTURES)) {
    if (!file.startsWith(`./${look.className}/`)) continue
    const picture = new Image()
    picture.fetchPriority = 'low'
    picture.src = address
  }
  for (const letters of document.fonts) letters.load().catch(() => {})
}
