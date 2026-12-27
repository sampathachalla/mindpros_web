// P01-C06 · Engagement process (LCG02). Text timeline, one unit long: a
// position is a scroll position. It matches the moments in process_s01.py.
import { sceneReveal } from '../../../../core/animation/TextMotion'

export const HOLD = { from: 0.1, to: 0.95 } // the text and its buttons are on screen

// Each view opens at 'from'; its button scrolls to 'rest'. 0 is the introduction.
export const VIEWS = [
  { from: 0, rest: 0.12 }, // the pump alone, its two fittings open
  { from: 0.16, rest: 0.302 }, // Discover: the radiator is in line with the pump
  { from: 0.34, rest: 0.545 }, // Design: three fans are screwed on
  { from: 0.55, rest: 0.735 }, // Deliver: both hoses have clicked in
  { from: 0.75, rest: 0.93 }, // Improve: the loop runs, warm has turned blue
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
