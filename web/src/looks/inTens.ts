/** Every picture fills up with 10 fixed bugs. Then that one is done, and the next one starts. */
export function inTens(fixed: number) {
  const done = Math.max(0, Math.ceil(fixed / 10) - 1)
  return { done, now: fixed - done * 10 }
}
