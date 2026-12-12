import { useEffect, useState } from 'react'

const REDUCED_QUERY = '(prefers-reduced-motion: reduce)'
const STORY_QUERY = '(min-width: 1024px) and (min-height: 640px)'

function readReducedMotion() {
  if (typeof window === 'undefined') return true
  return window.matchMedia(REDUCED_QUERY).matches
}

function readStoryMode() {
  if (typeof window === 'undefined') return 'stacked'
  if (window.matchMedia(REDUCED_QUERY).matches) return 'reduced'
  if (!window.matchMedia(STORY_QUERY).matches) return 'stacked'
  return 'cinematic'
}

function readPageVisible() {
  return typeof document === 'undefined' || document.visibilityState !== 'hidden'
}

export function useReducedMotion() {
  const [reducedMotion, setReducedMotion] = useState(readReducedMotion)

  useEffect(() => {
    const media = window.matchMedia(REDUCED_QUERY)
    const sync = () => setReducedMotion(media.matches)
    sync()
    media.addEventListener('change', sync)
    return () => media.removeEventListener('change', sync)
  }, [])

  return reducedMotion
}

export function usePageVisible() {
  const [visible, setVisible] = useState(readPageVisible)

  useEffect(() => {
    const sync = () => setVisible(readPageVisible())
    document.addEventListener('visibilitychange', sync)
    return () => document.removeEventListener('visibilitychange', sync)
  }, [])

  return visible
}

export function useStoryMode() {
  const [mode, setMode] = useState(readStoryMode)

  useEffect(() => {
    const reduced = window.matchMedia(REDUCED_QUERY)
    const story = window.matchMedia(STORY_QUERY)
    const sync = () => setMode(readStoryMode())
    reduced.addEventListener('change', sync)
    story.addEventListener('change', sync)
    return () => {
      reduced.removeEventListener('change', sync)
      story.removeEventListener('change', sync)
    }
  }, [])

  return mode
}

export function useReveal(ref, { threshold = 0.2, once = true } = {}) {
  const reducedMotion = useReducedMotion()
  const [inView, setInView] = useState(false)

  useEffect(() => {
    const node = ref.current
    if (!node) return undefined

    if (typeof IntersectionObserver === 'undefined') {
      setInView(true)
      return undefined
    }

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setInView(true)
          if (once) observer.disconnect()
        } else if (!once) {
          setInView(false)
        }
      },
      { threshold, rootMargin: '0px 0px -8% 0px' },
    )

    observer.observe(node)
    return () => observer.disconnect()
  }, [ref, threshold, once])

  return { revealed: reducedMotion || inView, inView, reducedMotion }
}

export function useTilt(reducedMotion) {
  const onPointerMove = (event) => {
    if (reducedMotion) return
    const node = event.currentTarget
    const rect = node.getBoundingClientRect()
    const x = (event.clientX - rect.left) / rect.width
    const y = (event.clientY - rect.top) / rect.height
    node.style.setProperty('--tilt-x', `${((0.5 - y) * 7).toFixed(2)}deg`)
    node.style.setProperty('--tilt-y', `${((x - 0.5) * 9).toFixed(2)}deg`)
    node.style.setProperty('--light-x', `${(x * 100).toFixed(1)}%`)
    node.style.setProperty('--light-y', `${(y * 100).toFixed(1)}%`)
  }

  const onPointerLeave = (event) => {
    const node = event.currentTarget
    node.style.setProperty('--tilt-x', '0deg')
    node.style.setProperty('--tilt-y', '0deg')
  }

  return { onPointerMove, onPointerLeave }
}
