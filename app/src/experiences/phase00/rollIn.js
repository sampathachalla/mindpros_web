// PHASE00 · The opening of a section plays by itself: after a click on the desk
// (DeskZoom.jsx) and after a click on the button to another section (jump.js).
import { getGSAP } from '../../core/animation/GSAPController'
import { scrollToY } from '../../core/scrolling/LenisProvider'

// Whether a section's film is drawn in the middle of the screen.
export function filmIsDrawn() {
  const middle = window.innerHeight / 2
  return [...document.querySelectorAll('[data-ready="true"]')].some((film) => {
    const { top, bottom } = film.getBoundingClientRect()
    if (top >= middle || bottom <= middle) return false
    film.style.transition = 'none' // its own fade-in would only be a wait here
    return true
  })
}

// Scrolls on through the scene for the visitor, from y, until they touch anything (`listen`).
export function rollIn(inside, trigger, y, options) {
  const { gsap } = getGSAP()
  const stop = new AbortController()
  const at = { y }
  const step = () => scrollToY(at.y, { immediate: true })
  step()
  const travel = gsap.to(at, {
    y: trigger.start + (trigger.end - trigger.start) * inside.rest,
    duration: inside.seconds,
    delay: 0.3,
    ease: 'none',
    onUpdate: step,
    onComplete: () => stop.abort(),
    ...options,
  })
  const listen = () => {
    for (const type of ['wheel', 'touchstart', 'pointerdown', 'keydown']) {
      window.addEventListener(type, () => { travel.kill(); stop.abort() }, { passive: true, signal: stop.signal })
    }
  }
  return { travel, stop, listen }
}
