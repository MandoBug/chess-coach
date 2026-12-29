import { useEffect } from 'react'

/** Let the keyboard press a button. A button says which key it wants, like data-key="ArrowRight". */
export function useKeys() {
  useEffect(() => {
    const onKey = ({ key, target, repeat, altKey, ctrlKey, metaKey, shiftKey }: KeyboardEvent) => {
      // Option and Command with an arrow mean something else in a browser, like going back.
      if (repeat || altKey || ctrlKey || metaKey || shiftKey) return
      if (target instanceof HTMLInputElement) return
      const buttons = [...document.querySelectorAll<HTMLButtonElement>('button[data-key]')]
      buttons.find((button) => button.dataset.key === key && button.checkVisibility())?.click()
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [])
}
