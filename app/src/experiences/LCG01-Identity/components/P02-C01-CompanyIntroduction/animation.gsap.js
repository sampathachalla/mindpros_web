// P02-C01 · Company introduction (LCG01). Text timeline, one unit long: a
// position is a scroll position. AREAS matches ZONES in company_s01.py.
const AREAS = { from: 0.57, step: 0.045 }

export function createAnimation({ gsap, scope }) {
  const q = gsap.utils.selector(scope)
  const timeline = gsap.timeline({ paused: true, defaults: { ease: 'power2.out' } })
    .fromTo(q('[data-eyebrow]'), { opacity: 0 }, { opacity: 1, duration: 0.04 }, 0.27)
    .fromTo(q('[data-line]'), { yPercent: 110 }, { yPercent: 0, duration: 0.07, stagger: 0.035, ease: 'power3.out' }, 0.3)
    .fromTo(q('[data-paragraph]'), { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.05 }, 0.45)
    .fromTo(q('[data-mark]'), { backgroundSize: '0% 1px' }, { backgroundSize: '100% 1px', duration: 0.04 }, 0.51)
  q('[data-area]').forEach((word, i) => {
    timeline.to(word, { color: '#7dd3fc', duration: 0.02, ease: 'none' }, AREAS.from + i * AREAS.step)
  })
  // The empty call keeps the timeline exactly one unit long.
  return timeline
    .to(q('[data-copy]'), { opacity: 0, duration: 0.05, ease: 'none' }, 0.94)
    .set({}, {}, 1)
}