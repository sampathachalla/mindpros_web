// P01-C01 · Hero (LCG01). Text timeline, one unit long, so its position is the
// scroll progress of the scene. It starts as the light crosses the lid.
import { sceneReveal } from '../../../../core/animation/TextMotion'

export const HOLD = { from: 0.82, to: 0.94 } // everything readable, picture almost still

export function createAnimation({ gsap, scope }) {
  const q = gsap.utils.selector(scope)
  return gsap.timeline({
    paused: true,
    data: sceneReveal(scope, { from: 0.5, to: HOLD.to + 0.06, label: '[data-eyebrow]', rest: ['[data-lead]', '[data-paragraph]', '[data-actions]'] }),
    defaults: { ease: 'power2.out' },
  })
    .fromTo(scope, { '--shade': 0 }, { '--shade': 1, duration: 0.1, ease: 'none' }, 0.46)
    .fromTo(q('[data-actions]'), { pointerEvents: 'none' }, { pointerEvents: 'auto', duration: 0.01 }, 0.5)
    .to(q('[data-copy]'), { opacity: 0, duration: 0.06, ease: 'none' }, HOLD.to)
}