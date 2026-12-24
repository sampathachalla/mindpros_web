// P04-C02 · Five Product Showcase (LCG05). Text motion. The product artwork
// and its bridges are timed by the shared ProductStage; this is only the live
// text swap, run inside the overlay's scoped gsap.context.
export function animateCopy({ gsap, scope, reducedMotion }) {
  const lines = scope.querySelectorAll('[data-line]')
  if (reducedMotion) {
    gsap.set(lines, { opacity: 1, y: 0 })
    return null
  }
  return gsap.fromTo(
    lines,
    { opacity: 0, y: 18 },
    { opacity: 1, y: 0, duration: 0.55, ease: 'power3.out', stagger: 0.06, overwrite: true },
  )
}
