import { useEffect, useRef, useState } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useGSAP } from '@gsap/react'

gsap.registerPlugin(ScrollTrigger, useGSAP)

const CINEMATIC_QUERY = '(min-width: 768px) and (min-height: 640px)'
const REDUCED_QUERY = '(prefers-reduced-motion: reduce)'
const TRIGGER_ID = 'mindpros-outcome-story'

function readMode() {
  if (typeof window === 'undefined') return 'stacked'
  if (window.matchMedia(REDUCED_QUERY).matches) return 'reduced'
  if (!window.matchMedia(CINEMATIC_QUERY).matches) return 'stacked'
  return 'cinematic'
}

// A scene holds fully visible until FADE_START away from its center, then
// eases out by FADE_END (the midpoint to its neighbour). The old 0.42 → 0.5
// window was only 8% of a scene, so cards popped in and out.
const FADE_START = 0.22
const FADE_END = 0.5

function smoothstep(t) {
  return t * t * (3 - 2 * t)
}

function paintScenes(nodes, progress) {
  const count = nodes.length
  if (!count) return 0
  const travel = progress * (count - 1)
  let closest = 0
  let closestDist = Infinity

  nodes.forEach((node, index) => {
    if (!node) return
    const delta = travel - index
    const dist = Math.abs(delta)
    let opacity = 0
    if (dist <= FADE_START) opacity = 1
    else if (dist < FADE_END) opacity = smoothstep((FADE_END - dist) / (FADE_END - FADE_START))
    const y = Math.max(-28, Math.min(28, delta * -56))
    const shown = opacity > 0.02
    node.style.opacity = opacity.toFixed(3)
    node.style.setProperty('--scene-delta', Math.max(-1, Math.min(1, delta)).toFixed(3))
    node.style.setProperty('--scene-focus', Math.max(0, 1 - dist * 2).toFixed(3))
    node.style.transform = shown
      ? `translate3d(0, ${y.toFixed(2)}px, 0)`
      : 'none'
    node.style.visibility = shown ? 'visible' : 'hidden'
    node.style.pointerEvents = opacity > 0.5 ? 'auto' : 'none'
    node.style.zIndex = shown ? String(Math.round((1 - dist) * 10)) : '0'
    const active = dist < 0.5
    const nextLive = active ? 'true' : 'false'
    if (node.dataset.live !== nextLive) {
      node.dataset.live = nextLive
      node.dataset.played = nextLive
    }
    node.setAttribute('aria-hidden', active ? 'false' : 'true')
    if (dist < closestDist) {
      closest = index
      closestDist = dist
    }
  })

  return closest
}

function clearScenes(nodes) {
  nodes.forEach((node) => {
    if (!node) return
    node.style.opacity = ''
    node.style.transform = ''
    node.style.visibility = ''
    node.style.pointerEvents = ''
    node.style.zIndex = ''
    node.style.removeProperty('--scene-delta')
    node.style.removeProperty('--scene-focus')
    node.removeAttribute('aria-hidden')
    node.dataset.played = 'true'
    node.dataset.live = 'false'
  })
}

export default function useOutcomeStory(pinRef, sceneRefs) {
  const [mode, setMode] = useState(readMode)
  const [activeScene, setActiveScene] = useState(0)
  const sceneRef = useRef(0)
  const progressRef = useRef(0)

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
    if (mode === 'cinematic') return undefined
    clearScenes(sceneRefs.current)
    sceneRef.current = 0
    return undefined
  }, [mode, sceneRefs])

  useGSAP(() => {
    if (mode !== 'cinematic' || !pinRef.current) return undefined

    const nodes = () => sceneRefs.current.filter(Boolean)
    const sync = (progress) => {
      progressRef.current = progress
      const next = paintScenes(nodes(), progress)
      if (sceneRef.current === next) return
      sceneRef.current = next
      setActiveScene(next)
    }

    const trigger = ScrollTrigger.create({
      id: TRIGGER_ID,
      trigger: pinRef.current,
      start: 'top top',
      end: () => `+=${Math.round(window.innerHeight * Math.max(nodes().length - 1, 1))}`,
      pin: true,
      pinSpacing: true,
      scrub: 0.4,
      // Rest on a scene, never on the dip between two of them.
      snap: {
        snapTo: 1 / Math.max(nodes().length - 1, 1),
        duration: { min: 0.2, max: 0.6 },
        delay: 0.08,
        ease: 'power1.inOut',
      },
      anticipatePin: 0,
      invalidateOnRefresh: true,
      onUpdate: (self) => sync(self.progress),
      onRefresh: (self) => sync(self.progress),
    })

    sync(trigger.progress)

    return () => {
      trigger.kill()
      clearScenes(sceneRefs.current)
    }
  }, { dependencies: [mode], revertOnUpdate: true })

  return { mode, activeScene: mode === 'cinematic' ? activeScene : 0, progressRef }
}
