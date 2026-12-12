import { useCallback, useEffect, useRef, useState } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useGSAP } from '@gsap/react'

gsap.registerPlugin(ScrollTrigger, useGSAP)

const CINEMATIC_QUERY = '(min-width: 1024px) and (min-height: 640px)'
const REDUCED_QUERY = '(prefers-reduced-motion: reduce)'
const TRIGGER_ID = 'mindpros-insights-field'

function readMode() {
  if (typeof window === 'undefined') return 'stacked'
  if (window.matchMedia(REDUCED_QUERY).matches) return 'reduced'
  if (!window.matchMedia(CINEMATIC_QUERY).matches) return 'stacked'
  return 'cinematic'
}

export default function useInsightsMotion({ heroRef, gridRef }) {
  const [mode, setMode] = useState(readMode)
  const [trackedMode, setTrackedMode] = useState(mode)
  const [heroEntered, setHeroEntered] = useState(false)
  const [near, setNear] = useState(false)

  if (mode !== trackedMode) {
    setTrackedMode(mode)
    setHeroEntered(false)
  }

  const heroIn = mode !== 'cinematic' || typeof IntersectionObserver === 'undefined' || heroEntered
  const progressRef = useRef(0)
  const requestFrameRef = useRef(() => {})
  const visibleRef = useRef(typeof document === 'undefined' || document.visibilityState !== 'hidden')

  const requestFrame = useCallback((fn) => {
    requestFrameRef.current = fn
    return () => {
      if (requestFrameRef.current === fn) requestFrameRef.current = () => {}
    }
  }, [])

  useEffect(() => {
    const reduced = window.matchMedia(REDUCED_QUERY)
    const cinematic = window.matchMedia(CINEMATIC_QUERY)
    const syncMode = () => setMode(readMode())

    reduced.addEventListener('change', syncMode)
    cinematic.addEventListener('change', syncMode)
    window.addEventListener('resize', syncMode)

    return () => {
      reduced.removeEventListener('change', syncMode)
      cinematic.removeEventListener('change', syncMode)
      window.removeEventListener('resize', syncMode)
    }
  }, [])

  useEffect(() => {
    const sync = () => {
      const visible = document.visibilityState !== 'hidden'
      visibleRef.current = visible
      if (visible) requestFrameRef.current()
    }

    document.addEventListener('visibilitychange', sync)
    return () => document.removeEventListener('visibilitychange', sync)
  }, [])

  useEffect(() => {
    if (mode !== 'cinematic') return undefined
    const node = heroRef.current
    if (!node) return undefined

    const observer = new IntersectionObserver(
      ([entry]) => setNear(Boolean(entry?.isIntersecting)),
      { rootMargin: '40% 0px' },
    )
    observer.observe(node)
    return () => observer.disconnect()
  }, [mode, heroRef])

  useEffect(() => {
    if (mode !== 'cinematic' || typeof IntersectionObserver === 'undefined') return undefined
    const node = heroRef.current
    if (!node) return undefined

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (!entry?.isIntersecting) return
        setHeroEntered(true)
        observer.disconnect()
      },
      { threshold: 0.28 },
    )
    observer.observe(node)
    return () => observer.disconnect()
  }, [mode, heroRef])

  useEffect(() => {
    const root = gridRef.current
    if (!root) return undefined

    const cards = () => [...root.querySelectorAll('.insights-card')]

    if (mode !== 'cinematic') {
      cards().forEach((card) => {
        card.classList.remove('is-revealed', 'is-instant')
      })
      return undefined
    }

    if (typeof IntersectionObserver === 'undefined') {
      cards().forEach((card) => card.classList.add('is-revealed', 'is-instant'))
      return undefined
    }

    let observer = null
    const reveal = (card, instant) => {
      if (instant) card.classList.add('is-instant')
      card.classList.add('is-revealed')
      observer?.unobserve(card)
    }

    observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return
          reveal(entry.target, false)
        })
      },
      { threshold: 0.16, rootMargin: '0px 0px -4% 0px' },
    )

    cards().forEach((card) => observer.observe(card))

    const onFocusIn = (event) => {
      const card = event.target.closest?.('.insights-card')
      if (!card || !root.contains(card)) return
      reveal(card, true)
    }

    root.addEventListener('focusin', onFocusIn)
    return () => {
      observer.disconnect()
      root.removeEventListener('focusin', onFocusIn)
    }
  }, [mode, gridRef])

  useGSAP(() => {
    const node = heroRef.current
    if (mode !== 'cinematic' || !node) return undefined

    const paint = () => {
      if (visibleRef.current) requestFrameRef.current()
    }

    const trigger = ScrollTrigger.create({
      id: TRIGGER_ID,
      trigger: node,
      start: 'top bottom',
      end: 'bottom top',
      scrub: true,
      invalidateOnRefresh: true,
      onUpdate: (self) => {
        progressRef.current = self.progress
        paint()
      },
      onRefresh: (self) => {
        progressRef.current = self.progress
        paint()
      },
    })

    progressRef.current = trigger.progress
    paint()

    return () => {
      trigger.kill()
    }
  }, { dependencies: [mode], revertOnUpdate: true })

  return {
    mode,
    heroIn,
    near: mode === 'cinematic' && near,
    progressRef,
    requestFrame,
  }
}
