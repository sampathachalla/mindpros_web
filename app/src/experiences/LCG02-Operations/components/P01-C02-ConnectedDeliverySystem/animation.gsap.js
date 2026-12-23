// P01-C02 · Connected delivery system (LCG02). Text timeline, one unit long: a
// position is a scroll position. It matches VIEWS in delivery_s01.py.
export const HOLD = { from: 0.12, to: 0.97 } // the text and its buttons are on screen

// Each route starts at 'from'; its button scrolls to 'rest'.
export const ROUTES = [
  { from: 0.16, rest: 0.32 }, // People: the memory lights
  { from: 0.34, rest: 0.505 }, // Products: the card is in its slot
  { from: 0.52, rest: 0.66 }, // Platforms: the pump ring turns
  { from: 0.7, rest: 0.875 }, // Programs: the line round the board is closed
]
export const ENDING = 0.89

// -1 before the first route, ROUTES.length once all four beat together.
export const routeAt = (p) => (p >= ENDING ? ROUTES.length : ROUTES.findLastIndex(({ from }) => p >= from))

export function createAnimation({ gsap, scope }) {
  const q = gsap.utils.selector(scope)
  const timeline = gsap.timeline({ paused: true, defaults: { ease: 'power2.out' } })
    .fromTo(scope, { '--shade': 0 }, { '--shade': 1, duration: 0.05, ease: 'none' }, 0.02)
    .fromTo(q('[data-copy]'), { pointerEvents: 'none' }, { pointerEvents: 'auto', duration: 0.01 }, 0.06)
    .fromTo(q('[data-section]'), { opacity: 0 }, { opacity: 1, duration: 0.03 }, 0.05)
    .fromTo(q('[data-line]'), { yPercent: 110 }, { yPercent: 0, duration: 0.04, ease: 'power3.out' }, 0.06)
    .fromTo(q('[data-subtitle]'), { opacity: 0 }, { opacity: 1, duration: 0.03 }, 0.085)
    .fromTo(q('[data-route]'), { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.025, stagger: 0.01 }, 0.095)
    .fromTo(q('[data-label="centre"]'), { opacity: 0 }, { opacity: 1, duration: 0.03 }, 0.115)
  // Each pair of words appears where its light arrives, leaves with the next route and returns for the ending.
  const arrive = [0.235, 0.42, 0.585, 0.77]
  q('[data-label]:not([data-label="centre"])').forEach((label, i) => {
    timeline.fromTo(label, { opacity: 0 }, { opacity: 1, duration: 0.025 }, arrive[i])
    if (i < arrive.length - 1) {
      timeline.to(label, { opacity: 0, duration: 0.02 }, ROUTES[i + 1].from).to(label, { opacity: 1, duration: 0.01 }, ENDING)
    }
  })
  return timeline
    .fromTo(q('[data-closing]'), { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.03 }, ENDING + 0.01)
    .to(q('[data-fade]'), { opacity: 0, duration: 0.025, ease: 'none' }, HOLD.to)
    // The empty call keeps the timeline exactly one unit long.
    .set({}, {}, 1)
}
