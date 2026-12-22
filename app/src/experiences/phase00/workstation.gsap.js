// PHASE00 · Master workstation. Entry timeline: a short fade up from black so
// the first paint never flashes. The camera move itself is in the
// Blender-rendered frames, played by scroll. Skipped for reduced motion.
import { prefersReducedMotion } from '../../core/animation/GSAPController'

export function createWorkstationAnimation({ gsap, scope }) {
  if (!scope || prefersReducedMotion()) return null
  return gsap.fromTo(scope, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.9, ease: 'power2.out' })
}
