import { useEffect, useState } from 'react'

const REDUCED_QUERY = '(prefers-reduced-motion: reduce)'
const CINEMATIC_QUERY = '(min-width: 1024px) and (min-height: 640px)'

export function readAboutMode() {
  if (typeof window === 'undefined') return 'stacked'
  if (window.matchMedia(REDUCED_QUERY).matches) return 'reduced'
  if (!window.matchMedia(CINEMATIC_QUERY).matches) return 'stacked'
  return 'cinematic'
}

export function canUseWebGL() {
  if (typeof document === 'undefined') return false
  try {
    const canvas = document.createElement('canvas')
    return Boolean(canvas.getContext('webgl2') || canvas.getContext('webgl'))
  } catch {
    return false
  }
}

export default function useAboutMode() {
  const [mode, setMode] = useState(readAboutMode)

  useEffect(() => {
    const reduced = window.matchMedia(REDUCED_QUERY)
    const cinematic = window.matchMedia(CINEMATIC_QUERY)
    const sync = () => setMode(readAboutMode())

    reduced.addEventListener('change', sync)
    cinematic.addEventListener('change', sync)
    window.addEventListener('resize', sync)

    return () => {
      reduced.removeEventListener('change', sync)
      cinematic.removeEventListener('change', sync)
      window.removeEventListener('resize', sync)
    }
  }, [])

  return mode
}
