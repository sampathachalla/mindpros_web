import { useEffect, useState } from 'react'

const REDUCED_QUERY = '(prefers-reduced-motion: reduce)'

function readReducedMotion() {
  if (typeof window === 'undefined') return true
  return window.matchMedia(REDUCED_QUERY).matches
}

export default function useHomeReveal(ref) {
  const [reducedMotion, setReducedMotion] = useState(readReducedMotion)
  const [revealed, setRevealed] = useState(readReducedMotion)
  const [active, setActive] = useState(readReducedMotion)
  const [pageVisible, setPageVisible] = useState(
    () => typeof document === 'undefined' || document.visibilityState !== 'hidden',
  )

  useEffect(() => {
    if (reducedMotion || (revealed && pageVisible)) setActive(true)
  }, [reducedMotion, revealed, pageVisible])

  useEffect(() => {
    const media = window.matchMedia(REDUCED_QUERY)
    const syncMotion = () => {
      const reduce = media.matches
      setReducedMotion(reduce)
      if (reduce) setRevealed(true)
    }
    const syncVisibility = () => {
      setPageVisible(document.visibilityState !== 'hidden')
    }

    syncMotion()
    syncVisibility()
    media.addEventListener('change', syncMotion)
    document.addEventListener('visibilitychange', syncVisibility)

    return () => {
      media.removeEventListener('change', syncMotion)
      document.removeEventListener('visibilitychange', syncVisibility)
    }
  }, [])

  useEffect(() => {
    const node = ref.current
    if (!node) return undefined

    if (typeof IntersectionObserver === 'undefined') {
      setRevealed(true)
      return undefined
    }

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setRevealed(true)
          observer.disconnect()
        }
      },
      { threshold: 0.2, rootMargin: '0px 0px -8% 0px' },
    )

    observer.observe(node)
    return () => observer.disconnect()
  }, [ref])

  return { revealed: active, reducedMotion, pageVisible }
}
