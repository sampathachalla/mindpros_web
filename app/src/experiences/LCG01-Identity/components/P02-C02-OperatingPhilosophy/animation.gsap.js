// P02-C02 · Operating philosophy (LCG01). Text timeline, one unit long: a
// position is a scroll position. The camera stops match KEYS in philosophy_s01_v002.py.
export const HOLD = { from: 0.12, to: 0.94 } // the text and its buttons are on screen

// Each view opens at 'from'; its button scrolls to 'rest'. 0 is the introduction.
export const VIEWS = [
  { from: 0, rest: 0.16 },
  { from: 0.2, rest: 0.4 }, // Clarity: the dots have drawn the outline
  { from: 0.42, rest: 0.655 }, // Fit: the processor is in its place
  { from: 0.665, rest: 0.925 }, // Continuity: memory and pump are running
]

export const viewAt = (p) => VIEWS.findLastIndex(({ from }) => p >= from)

export function createAnimation({ gsap, scope }) {
  const q = gsap.utils.selector(scope)
  return gsap.timeline({ paused: true, defaults: { ease: 'power2.out' } })
    .fromTo(q('[data-copy]'), { pointerEvents: 'none' }, { pointerEvents: 'auto', duration: 0.01 }, 0.02)
    .fromTo(q('[data-eyebrow]'), { opacity: 0 }, { opacity: 1, duration: 0.03 }, 0.02)
    .fromTo(q('[data-line]'), { yPercent: 110 }, { yPercent: 0, duration: 0.05, ease: 'power3.out' }, 0.03)
    .fromTo(q('[data-intro]'), { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.035 }, 0.065)
    .fromTo(q('[data-block]'), { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.03, stagger: 0.012 }, 0.085)
    .to(q('[data-copy]'), { opacity: 0, pointerEvents: 'none', duration: 0.045, ease: 'none' }, HOLD.to)
    .fromTo(scope, { '--shade': 1 }, { '--shade': 0, duration: 0.045, ease: 'none', immediateRender: false }, HOLD.to)
    // The empty call keeps the timeline exactly one unit long.
    .set({}, {}, 1)
}
