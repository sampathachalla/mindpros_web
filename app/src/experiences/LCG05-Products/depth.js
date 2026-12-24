// LCG05 · depth helpers (mouse only; touch keeps the scroll-driven motion,
// and callers skip these for reduced motion).
//   bindPointerDepth: layers move by their own amounts as the mouse crosses
//     an element, so near things move more than far things (parallax).
//   bindTilt: a card's picture tilts toward the mouse in 3D and a highlight
//     follows it across the card's glass (--mx / --my, used by its CSS).
// Each returns its cleanup.
import { getGSAP } from '../../core/animation/GSAPController'

const AXIS = { x: 'x', rotationY: 'x', y: 'y', rotationX: 'y' }

export function bindPointerDepth(el, layers) {
  if (!el) return () => {}
  const { gsap } = getGSAP()
  const ease = { duration: 0.9, ease: 'power3.out' }
  const setters = []
  layers.forEach(({ el: target, ...amounts }) => {
    if (!target) return
    Object.entries(amounts).forEach(([prop, k]) => {
      if (AXIS[prop]) setters.push([gsap.quickTo(target, prop, ease), AXIS[prop], k])
    })
  })
  const apply = (nx, ny) => setters.forEach(([set, axis, k]) => set((axis === 'x' ? nx : ny) * k))
  const move = (e) => {
    if (e.pointerType !== 'mouse') return
    const r = el.getBoundingClientRect()
    apply(((e.clientX - r.left) / r.width) * 2 - 1, ((e.clientY - r.top) / r.height) * 2 - 1)
  }
  const leave = () => apply(0, 0)
  el.addEventListener('pointermove', move)
  el.addEventListener('pointerleave', leave)
  return () => {
    el.removeEventListener('pointermove', move)
    el.removeEventListener('pointerleave', leave)
  }
}

export function bindTilt(card, picture, deg = 7) {
  if (!card || !picture) return () => {}
  const { gsap } = getGSAP()
  gsap.set(picture, { transformPerspective: 900, transformOrigin: '50% 50%' })
  const off = bindPointerDepth(card, [{ el: picture, rotationY: deg, rotationX: -deg }])
  const shine = (e) => {
    if (e.pointerType !== 'mouse') return
    const r = card.getBoundingClientRect()
    card.style.setProperty('--mx', `${((e.clientX - r.left) / r.width) * 100}%`)
    card.style.setProperty('--my', `${((e.clientY - r.top) / r.height) * 100}%`)
  }
  card.addEventListener('pointermove', shine)
  return () => {
    off()
    card.removeEventListener('pointermove', shine)
    gsap.set(picture, { clearProps: 'transform' })
  }
}
