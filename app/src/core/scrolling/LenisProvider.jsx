// One Lenis instance for the cinematic experience, driven by gsap.ticker (no
// separate requestAnimationFrame loop) and synced with ScrollTrigger.
// Skipped entirely when the visitor prefers reduced motion: native scrolling
// then drives ScrollTrigger directly.
import Lenis from 'lenis'
import 'lenis/dist/lenis.css'
import { createContext, useContext, useEffect, useState } from 'react'
import { getGSAP, prefersReducedMotion } from '../animation/GSAPController'

const LenisContext = createContext(null)
let liveInstance = null

export function getLenis() {
  return liveInstance
}

export default function LenisProvider({ enabled = true, children }) {
  const [lenis, setLenis] = useState(null)

  useEffect(() => {
    if (!enabled || prefersReducedMotion() || liveInstance) return undefined
    const { gsap, ScrollTrigger } = getGSAP()
    // anchors: a link to a section also works while the page is still gliding.
    const instance = new Lenis({ autoRaf: false, smoothWheel: true, syncTouch: false, anchors: { immediate: true } })
    const raf = (time) => instance.raf(time * 1000)
    instance.on('scroll', ScrollTrigger.update)
    gsap.ticker.add(raf)
    gsap.ticker.lagSmoothing(0)
    liveInstance = instance
    setLenis(instance)
    return () => {
      gsap.ticker.remove(raf)
      gsap.ticker.lagSmoothing(500, 33)
      instance.destroy()
      if (liveInstance === instance) liveInstance = null
      setLenis(null)
    }
  }, [enabled])

  return <LenisContext.Provider value={lenis}>{children}</LenisContext.Provider>
}

export function useLenis() {
  return useContext(LenisContext)
}

// Scroll to a position with Lenis when it is running, natively otherwise.
export function scrollToY(y, { immediate = false } = {}) {
  if (liveInstance) liveInstance.scrollTo(y, { immediate })
  else window.scrollTo({ top: y, behavior: immediate ? 'instant' : 'smooth' })
}
