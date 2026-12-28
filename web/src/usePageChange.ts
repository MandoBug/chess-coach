import { useEffect, useState } from 'react'

export interface PageChange {
  /** How long the old page takes to go, and the new one to come in. In milliseconds. */
  leave: number
  arrive: number
}

type Phase = 'still' | 'leaving' | 'arriving'

/** Let the old page leave before the new one arrives. The look decides how that looks. */
export function usePageChange<T>(wanted: T, { leave, arrive }: PageChange) {
  const [shown, setShown] = useState(wanted)
  const [phase, setPhase] = useState<Phase>('still')

  useEffect(() => {
    if (wanted === shown) {
      // I changed my mind halfway, so bring the same page back.
      setPhase((now) => (now === 'leaving' ? 'arriving' : now))
      return
    }
    setPhase('leaving')
    const swap = setTimeout(
      () => {
        setShown(wanted)
        setPhase('arriving')
      },
      wantsLessMotion() ? 0 : leave,
    )
    return () => clearTimeout(swap)
  }, [wanted, shown, leave])

  useEffect(() => {
    if (phase !== 'arriving') return
    const finish = setTimeout(() => setPhase('still'), arrive)
    return () => clearTimeout(finish)
  }, [phase, shown, arrive])

  return { shown, phase }
}

const wantsLessMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches
