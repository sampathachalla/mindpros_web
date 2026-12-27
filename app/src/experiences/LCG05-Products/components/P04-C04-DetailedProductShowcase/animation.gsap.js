// P04-C04 · Detailed Product Showcase (LCG05). Opening shrinks the live art and
// shifts it right while the expanded text comes in; closing puts the art back.
// The product's ambient motion keeps running inside the smaller art.
const ART_OPEN = { scale: 0.8, xPercent: 6, transformOrigin: '100% 50%' }
// The film fills the stage with its room: it only slides right (a shrink would show the room's edges).
const FILM_OPEN = { xPercent: 12 }

// The art only shrinks in the side-by-side layout; stacked, it sits above the text.
const sideBySide = (art, stage) => art.getBoundingClientRect().width < stage.getBoundingClientRect().width * 0.9

export function openDetails({ gsap, art, stage, panel, reducedMotion }) {
  const lines = panel.querySelectorAll('[data-line]')
  // The film's host fills the stage, beside the text: it always moves aside.
  const film = art?.hasAttribute('data-world-host')
  const shrink = art && (film || sideBySide(art, stage))
  const to = film ? FILM_OPEN : ART_OPEN
  if (reducedMotion) {
    if (shrink) gsap.set(art, to)
    return null
  }
  const tl = gsap.timeline()
  if (shrink) tl.to(art, { ...to, duration: 0.6, ease: 'power3.inOut' }, 0)
  return tl
    .fromTo(panel, { opacity: 0, x: -24 }, { opacity: 1, x: 0, duration: 0.5, ease: 'power3.out' }, 0.1)
    .fromTo(lines, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.45, stagger: 0.04, ease: 'power3.out' }, 0.2)
}

export function closeDetails({ gsap, art, reducedMotion }) {
  if (!art) return null
  return gsap.to(art, { scale: 1, xPercent: 0, duration: reducedMotion ? 0 : 0.5, ease: 'power3.inOut', clearProps: 'transform' })
}
