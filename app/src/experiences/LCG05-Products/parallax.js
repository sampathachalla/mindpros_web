// LCG05 · scroll parallax and type reveals for the editorial sections
// (P04-C01, P04-C03, P04-C05). Everything is driven by data attributes:
//   data-speed="0.2"   the element drifts against the scroll: positive values
//                      lag behind (feel further away), negative run ahead.
//                      The value is the share of half a viewport it travels.
//   data-shift="-1"    a headline line slides sideways as the section passes
//                      (-1 to the left, 1 to the right), for kinetic type.
//   data-lines         a headline whose [data-line] > span children rise
//                      out of a mask, one line after another, on entry.
//   data-fade          fades and rises once on entry.
// Reduced motion: nothing moves and everything is shown as is.
import { useLayoutEffect } from 'react'
import { getGSAP } from '../../core/animation/GSAPController'

export function useParallax(ref, { enabled = true } = {}) {
  useLayoutEffect(() => {
    const root = ref.current
    if (!enabled || !root) return undefined
    const { gsap, ScrollTrigger } = getGSAP()
    const ctx = gsap.context(() => {
      const range = () => window.innerHeight * 0.5
      root.querySelectorAll('[data-speed]').forEach((el) => {
        const s = Number(el.dataset.speed) || 0
        gsap.fromTo(el, { y: () => s * range() }, {
          y: () => -s * range(),
          ease: 'none',
          scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: true, invalidateOnRefresh: true },
        })
      })
      root.querySelectorAll('[data-shift]').forEach((el) => {
        const dir = Number(el.dataset.shift) || 0
        gsap.fromTo(el, { xPercent: -dir * 4 }, {
          xPercent: dir * 4,
          ease: 'none',
          scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: true },
        })
      })
      root.querySelectorAll('[data-lines]').forEach((el) => {
        gsap.from(el.querySelectorAll('[data-line] > span'), {
          yPercent: 112,
          rotate: 2,
          transformOrigin: '0% 100%',
          duration: 1.15,
          ease: 'power4.out',
          stagger: 0.09,
          scrollTrigger: { trigger: el, start: 'top 85%', once: true },
        })
      })
      root.querySelectorAll('[data-fade]').forEach((el) => {
        gsap.from(el, {
          opacity: 0,
          y: 28,
          duration: 0.9,
          ease: 'power3.out',
          scrollTrigger: { trigger: el, start: 'top 90%', once: true },
        })
      })
    }, root)
    ScrollTrigger.refresh()
    return () => ctx.revert()
  }, [ref, enabled])
}
