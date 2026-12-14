import { useCallback, useEffect, useRef, useState } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useGSAP } from '@gsap/react'
import { SCENE_COUNT, STORY_COUNT, progressForScene, sceneFromProgress } from './heroScenes'

gsap.registerPlugin(ScrollTrigger, useGSAP)

const CINEMATIC_QUERY = '(min-width: 768px) and (min-height: 640px)'
const REDUCED_QUERY = '(prefers-reduced-motion: reduce)'

// Hold the current scene until progress moves this far (as a share of one
// scene) past a boundary, so small scroll jitter can't flip scenes back and forth.
const SCENE_HYSTERESIS = 0.08

function settleScene(progress, current, count) {
  const raw = sceneFromProgress(progress, count)
  if (raw === current || Math.abs(raw - current) > 1) return raw
  const boundary = Math.max(raw, current) / count
  return Math.abs(progress - boundary) < SCENE_HYSTERESIS / count ? current : raw
}

function readMode() {
  if (typeof window === 'undefined') return 'stacked'
  if (window.matchMedia(REDUCED_QUERY).matches) return 'reduced'
  if (!window.matchMedia(CINEMATIC_QUERY).matches) return 'stacked'
  return 'cinematic'
}

export default function useHeroStory({ pinRef, sceneRefs }) {
  const [mode, setMode] = useState(readMode)
  const [activeScene, setActiveScene] = useState(0)
  const triggerRef = useRef(null)
  const progressRef = useRef(0)
  const sceneRef = useRef(0)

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

  useGSAP(() => {
    if (mode !== 'cinematic' || !pinRef.current) return undefined

    const trigger = ScrollTrigger.create({
      id: 'mindpros-hero-story',
      trigger: pinRef.current,
      start: 'top top',
      end: () => `+=${Math.round(window.innerHeight * STORY_COUNT)}`,
      pin: true,
      pinSpacing: true,
      scrub: 0.45,
      anticipatePin: 0,
      invalidateOnRefresh: true,
      onUpdate: (self) => {
        progressRef.current = self.progress
        const next = settleScene(self.progress, sceneRef.current, STORY_COUNT)
        if (sceneRef.current === next) return
        sceneRef.current = next
        setActiveScene(next)
      },
      onRefresh: (self) => {
        progressRef.current = self.progress
        const next = sceneFromProgress(self.progress, STORY_COUNT)
        sceneRef.current = next
        setActiveScene(next)
      },
    })

    triggerRef.current = trigger
    progressRef.current = trigger.progress
    sceneRef.current = sceneFromProgress(trigger.progress, STORY_COUNT)
    setActiveScene(sceneRef.current)

    return () => {
      trigger.kill()
      triggerRef.current = null
    }
  }, { dependencies: [mode], revertOnUpdate: true })

  useEffect(() => {
    if (mode === 'cinematic') return undefined

    const nodes = sceneRefs.current.filter(Boolean)
    if (nodes.length === 0) return undefined

    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((entry) => entry.isIntersecting)
          .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0]

        if (!visible) return
        const next = Number(visible.target.dataset.scene)
        if (!Number.isNaN(next)) setActiveScene(next)
      },
      {
        threshold: [0.35, 0.55, 0.75],
        rootMargin: '-18% 0px -32% 0px',
      },
    )

    nodes.forEach((node) => observer.observe(node))
    return () => observer.disconnect()
  }, [mode, sceneRefs])

  const goToScene = useCallback((sceneIndex) => {
    const count = mode === 'cinematic' ? STORY_COUNT : SCENE_COUNT
    const next = Math.max(0, Math.min(count - 1, sceneIndex))

    if (mode === 'cinematic') {
      const trigger = triggerRef.current ?? ScrollTrigger.getById('mindpros-hero-story')
      if (!trigger) {
        sceneRef.current = next
        setActiveScene(next)
        return
      }
      const y = trigger.start + (trigger.end - trigger.start) * progressForScene(next, STORY_COUNT)
      window.scrollTo({ top: y, behavior: 'smooth' })
      return
    }

    setActiveScene(next)

    if (mode === 'reduced') {
      const target = sceneRefs.current[next]
      target?.scrollIntoView({ behavior: 'auto', block: 'nearest' })
      return
    }

    const target = sceneRefs.current[next]
    target?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }, [mode, sceneRefs])

  return { mode, activeScene, goToScene, progressRef }
}
