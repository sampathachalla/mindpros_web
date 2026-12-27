// P06-C06 · Working relationship (LCG02). Text timeline, one unit long: a
// position is a scroll position. It matches the moments in relationship_s01.py.
import { sceneReveal } from '../../../../core/animation/TextMotion'

export const HOLD = { from: 0.13, to: 0.95 } // the text and its buttons are on screen

// Each view opens at 'from'; its button scrolls to 'rest'. 0 is the introduction.
export const VIEWS = [
  { from: 0, rest: 0.16 }, // the graphics card has turned into its place
  { from: 0.165, rest: 0.365 }, // Clear expectations: the power plug is in
  { from: 0.4, rest: 0.6 }, // Integrated delivery: the cable has reached the board
  { from: 0.62, rest: 0.92 }, // Operational continuity: everything is back and runs
]

export const viewAt = (p) => VIEWS.findLastIndex(({ from }) => p >= from)

export function createAnimation({ gsap, scope }) {
  const q = gsap.utils.selector(scope)
  return gsap.timeline({
    paused: true,
    data: sceneReveal(scope, { from: 0.018, to: HOLD.to + 0.045, label: '[data-eyebrow]', rest: ['[data-intro]', '[data-block]'] }),
    defaults: { ease: 'power2.out' },
  })
    .fromTo(scope, { '--shade': 0 }, { '--shade': 1, duration: 0.03, ease: 'none' }, 0)
    .fromTo(q('[data-copy]'), { pointerEvents: 'none' }, { pointerEvents: 'auto', duration: 0.01 }, 0.018)
    .to(q('[data-copy]'), { opacity: 0, pointerEvents: 'none', duration: 0.045, ease: 'none' }, HOLD.to)
    .to(scope, { '--shade': 0, duration: 0.045, ease: 'none' }, HOLD.to)
    // The empty call keeps the timeline exactly one unit long.
    .set({}, {}, 1)
}
