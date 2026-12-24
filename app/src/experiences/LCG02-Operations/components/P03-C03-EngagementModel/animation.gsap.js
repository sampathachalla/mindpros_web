// P03-C03 · Engagement model (LCG02). Text timeline, one unit long: a
// position is a scroll position. It matches VIEWS in engagement_s01_v002.py.
export const HOLD = { from: 0.15, to: 0.95 } // the text and its buttons are on screen

// Each view opens at 'from'; its button scrolls to 'rest'. 0 is the introduction.
export const VIEWS = [
  { from: 0, rest: 0.18 },
  { from: 0.2, rest: 0.37 }, // Constraint: the notch misses the key, the stick stops
  { from: 0.44, rest: 0.645 }, // Match: turned round, it is in its slot
  { from: 0.68, rest: 0.93 }, // Carry through: both sticks are in, the light goes on
]

export const viewAt = (p) => VIEWS.findLastIndex(({ from }) => p >= from)

export function createAnimation({ gsap, scope }) {
  const q = gsap.utils.selector(scope)
  return gsap.timeline({ paused: true, defaults: { ease: 'power2.out' } })
    .fromTo(scope, { '--shade': 0 }, { '--shade': 1, duration: 0.04, ease: 'none' }, 0.01)
    .fromTo(q('[data-copy]'), { pointerEvents: 'none' }, { pointerEvents: 'auto', duration: 0.01 }, 0.045)
    .fromTo(q('[data-eyebrow]'), { opacity: 0 }, { opacity: 1, duration: 0.03 }, 0.045)
    .fromTo(q('[data-line]'), { yPercent: 110 }, { yPercent: 0, duration: 0.04, ease: 'power3.out', stagger: 0.015 }, 0.055)
    .fromTo(q('[data-intro]'), { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.035 }, 0.1)
    .fromTo(q('[data-block]'), { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.03, stagger: 0.012 }, 0.12)
    .to(q('[data-copy]'), { opacity: 0, pointerEvents: 'none', duration: 0.045, ease: 'none' }, HOLD.to)
    .to(scope, { '--shade': 0, duration: 0.045, ease: 'none' }, HOLD.to)
    // The empty call keeps the timeline exactly one unit long.
    .set({}, {}, 1)
}
