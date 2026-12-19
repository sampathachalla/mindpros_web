import { useGSAP } from '@gsap/react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { lcg01Config } from './LCG01Config'

gsap.registerPlugin(useGSAP, ScrollTrigger)

export default function useLCG01Timeline({ section, stage, enabled, seekProgress }) {
  useGSAP(() => {
    if (!enabled) return
    const shortViewport = window.matchMedia(lcg01Config.responsive.staticQuery)
    const applyProgress = (progress) => {
      // ScrollTrigger can see the clipped scroll range before React removes the pin.
      if (!shortViewport.matches) seekProgress(progress)
    }
    const target = { progress: 0 }
    const animation = gsap.to(target, {
      progress: 1,
      duration: 1,
      ease: 'none',
      paused: true,
      onUpdate: () => applyProgress(target.progress),
    })
    const trigger = ScrollTrigger.create({
      id: 'lcg01',
      trigger: section.current,
      animation,
      start: 'top top',
      end: () => `+=${Math.max(1, section.current.offsetHeight - stage.current.offsetHeight)}`,
      scrub: lcg01Config.scroll.scrubSeconds,
      onRefresh: ({ progress }) => {
        animation.totalProgress(progress, true)
        applyProgress(progress)
      },
    })
    applyProgress(trigger.progress)

    let request = 0
    let disposed = false
    const refresh = () => {
      if (disposed || request) return
      request = requestAnimationFrame(() => {
        request = 0
        trigger.refresh()
      })
    }
    const size = new ResizeObserver(refresh)
    size.observe(stage.current)
    size.observe(section.current)
    document.fonts?.ready.then(refresh)
    document.fonts?.addEventListener('loadingdone', refresh)

    return () => {
      disposed = true
      cancelAnimationFrame(request)
      size.disconnect()
      document.fonts?.removeEventListener('loadingdone', refresh)
    }
  }, { scope: section, dependencies: [enabled, seekProgress], revertOnUpdate: true })
}
