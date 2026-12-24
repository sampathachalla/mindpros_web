// P05-C01 · Government Introduction (LCG07). Text timeline, one unit long: a
// position is a scroll position. The text arrives as the camera settles.
export function createAnimation({ gsap, scope }) {
  const q = gsap.utils.selector(scope)
  return gsap.timeline({ paused: true, defaults: { ease: 'power2.out' } })
    .fromTo(scope, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.03, ease: 'none' }, 0.58)
    .fromTo(q('[data-eyebrow]'), { opacity: 0 }, { opacity: 1, duration: 0.05 }, 0.6)
    .fromTo(q('[data-headline]'), { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.07 }, 0.63)
    .fromTo(q('[data-body]'), { opacity: 0 }, { opacity: 1, duration: 0.07 }, 0.68)
    // The empty call keeps the timeline exactly one unit long.
    .set({}, {}, 1)
}
