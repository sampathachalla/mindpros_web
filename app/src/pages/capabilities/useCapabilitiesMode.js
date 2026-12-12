import { useEffect, useState } from 'react'

const REDUCED_QUERY = '(prefers-reduced-motion: reduce)'
const CINEMATIC_QUERY = '(min-width: 768px) and (min-height: 640px)'

export function readReducedMotion() {
  if (typeof window === 'undefined') return true
  return window.matchMedia(REDUCED_QUERY).matches
}

export function readCapabilitiesMode() {
  if (typeof window === 'undefined') return 'stacked'
  if (window.matchMedia(REDUCED_QUERY).matches) return 'reduced'
  if (!window.matchMedia(CINEMATIC_QUERY).matches) return 'stacked'
  return 'cinematic'
}

export default function useCapabilitiesMode() {
  const [mode, setMode] = useState(readCapabilitiesMode)

  useEffect(() => {
    const reduced = window.matchMedia(REDUCED_QUERY)
    const cinematic = window.matchMedia(CINEMATIC_QUERY)
    const syncMode = () => setMode(readCapabilitiesMode())

    reduced.addEventListener('change', syncMode)
    cinematic.addEventListener('change', syncMode)
    window.addEventListener('resize', syncMode)

    return () => {
      reduced.removeEventListener('change', syncMode)
      cinematic.removeEventListener('change', syncMode)
      window.removeEventListener('resize', syncMode)
    }
  }, [])

  return mode
}
