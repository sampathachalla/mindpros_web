// LCG05 · motion for the sections around the carousel (P04-C01, P04-C03,
// P04-C05). The section's build function returns { intro, idle, ... } paused
// timelines.
//   - With a scroll config the intro is scrubbed by the scroll position (and
//     optionally pinned), so scrolling back plays it backwards.
//   - Without one, the intro plays once when the section reaches mid-screen.
// Either way the idle loop runs only once the intro is complete and while the
// section is on screen. Reduced motion: build leaves the final pose and returns
// no timelines.
import { useEffect, useLayoutEffect, useRef } from 'react'
import { getGSAP } from '../../core/animation/GSAPController'

export function useSectionMotion(ref, build, { reducedMotion, enabled = true, scroll = null, id = 'section' }) {
  const motion = useRef({})
  const visible = useRef(false)
  const scrollKey = scroll ? `${scroll.start}|${scroll.end}|${scroll.pin ? 1 : 0}` : ''

  useLayoutEffect(() => {
    const root = ref.current
    if (!enabled || !root) return undefined
    const { gsap, ScrollTrigger } = getGSAP()
    let idleStarted = false
    const sync = () => {
      const { intro, idle } = motion.current
      if (!idle) return
      const done = !intro || intro.progress() > 0.999
      if (done && visible.current) {
        idleStarted = true
        idle.play()
      } else if (!done && idleStarted) {
        // Back into the intro: rewind the loop so the two never disagree.
        idle.pause(0)
        idleStarted = false
      } else {
        idle.pause()
      }
    }
    const ctx = gsap.context(() => {
      motion.current = build({ gsap, root, reducedMotion }) || {}
      const { intro } = motion.current
      if (!intro) return
      intro.eventCallback('onUpdate', sync)
      intro.eventCallback('onComplete', sync)
      if (scroll) {
        ScrollTrigger.create({
          id: `${id}:intro`,
          // A scroll config may name a part of the section to measure from.
          trigger: (scroll.trigger && root.querySelector(scroll.trigger)) || root,
          start: scroll.start,
          end: scroll.end,
          pin: scroll.pin ?? false,
          anticipatePin: scroll.pin ? 1 : 0,
          scrub: scroll.scrub ?? 0.8,
          animation: intro,
          invalidateOnRefresh: true,
        })
      }
    }, root)
    motion.current.sync = sync
    if (scroll) {
      // Measure in page order, as the core scene triggers do.
      ScrollTrigger.sort()
      ScrollTrigger.refresh()
    }
    return () => {
      ctx.revert()
      motion.current = {}
    }
    // scrollKey stands for the scroll config's values.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ref, build, reducedMotion, enabled, scrollKey, id])

  useEffect(() => {
    const root = ref.current
    if (!enabled || !root) return undefined
    const update = (on) => {
      visible.current = on
      const { intro } = motion.current
      if (!scroll && on && intro && intro.progress() === 0) intro.play()
      motion.current.sync?.()
    }
    if (typeof IntersectionObserver === 'undefined') {
      update(true)
      return undefined
    }
    // On screen = any part of the section inside the middle half of the
    // viewport, which also works for sections taller than the screen.
    const io = new IntersectionObserver(([e]) => update(e.isIntersecting), { rootMargin: '-25% 0px -25% 0px' })
    io.observe(root)
    return () => io.disconnect()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ref, enabled, reducedMotion, scrollKey])

  return motion
}
