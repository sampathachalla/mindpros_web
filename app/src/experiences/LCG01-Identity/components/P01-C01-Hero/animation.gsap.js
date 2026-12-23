// P01-C01 · Hero (LCG01). Text timeline, one unit long, so its position is the
// scroll progress of the scene. It starts as the light crosses the lid.
export const HOLD = { from: 0.82, to: 0.94 } // everything readable, picture almost still

export function createAnimation({ gsap, scope }) {
  const q = gsap.utils.selector(scope)
  return gsap.timeline({ paused: true, defaults: { ease: 'power2.out' } })
    .fromTo(scope, { '--shade': 0 }, { '--shade': 1, duration: 0.1, ease: 'none' }, 0.46)
    .fromTo(q('[data-eyebrow]'), { opacity: 0 }, { opacity: 1, duration: 0.04 }, 0.52)
    .fromTo(q('[data-line]'), { yPercent: 110 }, { yPercent: 0, duration: 0.07, stagger: 0.035, ease: 'power3.out' }, 0.55)
    .fromTo(q('[data-lead]'), { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.05 }, 0.66)
    .fromTo(q('[data-paragraph]'), { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.05 }, 0.71)
    .fromTo(q('[data-actions]'), { opacity: 0, pointerEvents: 'none' }, { opacity: 1, pointerEvents: 'auto', duration: 0.05 }, 0.77)
    .to(q('[data-copy]'), { opacity: 0, duration: 0.06, ease: 'none' }, HOLD.to)
}