// Goes to a scene directly: the picture dims to black, the page moves, and the
// scene lights up at a place where its text can be read.
import { getGSAP, prefersReducedMotion } from '../../core/animation/GSAPController'
import { scrollToY } from '../../core/scrolling/LenisProvider'

// Share of each scene's scroll at which its introduction is on screen.
const ARRIVE = {
  'PC-OVERVIEW': 0.42,
  'P01-C01': 0.88,
  'P02-C01': 0.56,
  'P02-C02': 0.16,
  'P01-C02': 0.14,
  'P03-C03': 0.18,
  'P01-C06': 0.12,
  'P06-C05': 0.17,
  'P06-C06': 0.16,
  'PC-EXIT': 1,
}

let cover = null

export function jumpTo(sceneId) {
  const trigger = getGSAP().ScrollTrigger.getById(`scene:${sceneId}`)
  if (!trigger || prefersReducedMotion()) {
    document.getElementById(sceneId)?.scrollIntoView({ behavior: 'instant' })
    return
  }
  if (cover) return
  cover = document.createElement('div')
  cover.className = 'mp-jump-cover'
  cover.setAttribute('aria-hidden', 'true')
  document.body.append(cover)
  getGSAP().gsap.timeline({ onComplete: () => { cover.remove(); cover = null } })
    .fromTo(cover, { opacity: 0 }, { opacity: 1, duration: 0.35, ease: 'power1.in' })
    .add(() => scrollToY(trigger.start + (trigger.end - trigger.start) * ARRIVE[sceneId], { immediate: true }))
    .to(cover, { opacity: 0, duration: 0.6, ease: 'power1.out' }, '+=0.35')
}
