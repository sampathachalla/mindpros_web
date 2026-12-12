import { useCallback, useEffect, useRef, useState } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useGSAP } from '@gsap/react'
import { CHAPTER_COUNT, chapterFromProgress, progressForChapter } from './clientsContent'

gsap.registerPlugin(ScrollTrigger, useGSAP)

const CINEMATIC_QUERY = '(min-width: 1024px) and (min-height: 640px)'
const REDUCED_QUERY = '(prefers-reduced-motion: reduce)'
const TRIGGER_ID = 'mindpros-clients-story'

function readMode() {
  if (typeof window === 'undefined') return 'stacked'
  if (window.matchMedia(REDUCED_QUERY).matches) return 'reduced'
  if (!window.matchMedia(CINEMATIC_QUERY).matches) return 'stacked'
  return 'cinematic'
}

export default function useClientsStory({ pinRef, chapterRefs }) {
  const [mode, setMode] = useState(readMode)
  const [activeChapter, setActiveChapter] = useState(0)
  const [near, setNear] = useState(false)
  const chapterRef = useRef(0)
  const triggerRef = useRef(null)
  const progressRef = useRef(0)
  const requestFrameRef = useRef(() => {})
  const pageVisibleRef = useRef(true)

  const commitChapter = useCallback((next) => {
    if (chapterRef.current === next) return
    chapterRef.current = next
    setActiveChapter(next)
  }, [])

  const requestFrame = useCallback((fn) => {
    requestFrameRef.current = fn
    return () => {
      if (requestFrameRef.current === fn) requestFrameRef.current = () => {}
    }
  }, [])

  const paint = useCallback(() => {
    if (!pageVisibleRef.current) return
    requestFrameRef.current()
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
      pageVisibleRef.current = visible
      if (visible) requestFrameRef.current()
    }

    document.addEventListener('visibilitychange', sync)
    return () => document.removeEventListener('visibilitychange', sync)
  }, [])

  useEffect(() => {
    const node = pinRef.current
    if (mode !== 'cinematic' || !node) {
      setNear(false)
      return undefined
    }

    const observer = new IntersectionObserver(
      ([entry]) => setNear(entry.isIntersecting),
      { rootMargin: '40% 0px' },
    )
    observer.observe(node)
    return () => observer.disconnect()
  }, [mode, pinRef])

  useGSAP(() => {
    if (mode !== 'cinematic' || !pinRef.current) return undefined

    const trigger = ScrollTrigger.create({
      id: TRIGGER_ID,
      trigger: pinRef.current,
      start: 'top top',
      end: () => `+=${Math.round(window.innerHeight * CHAPTER_COUNT)}`,
      pin: true,
      pinSpacing: true,
      scrub: 0.45,
      anticipatePin: 0,
      invalidateOnRefresh: true,
      onUpdate: (self) => {
        progressRef.current = self.progress
        commitChapter(chapterFromProgress(self.progress))
        paint()
      },
      onRefresh: (self) => {
        progressRef.current = self.progress
        commitChapter(chapterFromProgress(self.progress))
        paint()
      },
    })

    triggerRef.current = trigger
    progressRef.current = trigger.progress
    commitChapter(chapterFromProgress(trigger.progress))
    paint()

    return () => {
      trigger.kill()
      triggerRef.current = null
    }
  }, { dependencies: [mode, commitChapter, paint], revertOnUpdate: true })

  useEffect(() => {
    if (mode === 'cinematic') return undefined

    const nodes = chapterRefs.current.filter(Boolean)
    if (nodes.length === 0) return undefined

    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((entry) => entry.isIntersecting)
          .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0]

        if (!visible) return
        const next = Number(visible.target.dataset.chapter)
        if (!Number.isNaN(next)) commitChapter(next)
      },
      {
        threshold: [0.35, 0.55, 0.75],
        rootMargin: '-18% 0px -32% 0px',
      },
    )

    nodes.forEach((node) => observer.observe(node))
    return () => observer.disconnect()
  }, [mode, chapterRefs, commitChapter])

  const goToChapter = useCallback((chapterIndex) => {
    const next = Math.max(0, Math.min(CHAPTER_COUNT - 1, chapterIndex))

    if (mode === 'cinematic') {
      const trigger = triggerRef.current ?? ScrollTrigger.getById(TRIGGER_ID)
      if (!trigger) {
        commitChapter(next)
        return
      }
      const y = trigger.start + (trigger.end - trigger.start) * progressForChapter(next)
      window.scrollTo({ top: y, behavior: 'smooth' })
      return
    }

    commitChapter(next)
    const target = chapterRefs.current[next]
    target?.scrollIntoView({
      behavior: mode === 'reduced' ? 'auto' : 'smooth',
      block: 'start',
    })
  }, [mode, chapterRefs, commitChapter])

  return { mode, activeChapter, goToChapter, progressRef, requestFrame, near }
}
