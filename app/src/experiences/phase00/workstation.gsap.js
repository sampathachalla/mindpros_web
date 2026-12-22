// PHASE00 · Master workstation. Entry timeline: a short fade up from black so
// the first paint never flashes. No camera move: the workstation is a still
// until Blender-rendered camera animation exists. Skipped for reduced motion.
import { prefersReducedMotion } from '../../core/animation/GSAPController'

export function createWorkstationAnimation({ gsap, scope }) {
  if (!scope || prefersReducedMotion()) return null
  return gsap.fromTo(scope, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.9, ease: 'power2.out' })
}
