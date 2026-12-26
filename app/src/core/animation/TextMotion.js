// Text motion for the film sections (LCG03, LCG04, LCG07, LCG08, LCG09): the
// moves of LCG05's type, timed by each section's story clock instead of a
// play-once trigger, so they run forwards and back with the scroll.
//   Headings (h1–h3) are split into their lines. Each line rises out of a mask
//   with a slight tilt, one after another (masked line rise); while the text is
//   on screen the lines drift sideways, neighbours in opposite directions.
//   Every other line of copy (labels, paragraphs, list points, links, fields)
//   fades in and rises in reading order, so each new block of text swaps in
//   line by line (fade and rise, copy swap).
// An element with its own timing carries data-own-motion: it is left alone, and
// a heading holding one fades and rises whole instead of being split (a split
// would replace the element its own timing moves).
// textMotion(root, from, to) returns { update(T), revert() }, or null when the
// visitor prefers reduced motion; the caller then keeps its plain fade.
import gsap from 'gsap'
import { SplitText } from 'gsap/SplitText'
import { prefersReducedMotion } from './GSAPController'

gsap.registerPlugin(SplitText)

const HEADINGS = 'h1, h2, h3'
const ITEMS = 'p, li, button, a, img, label, input, textarea, select, dt, dd, h4, h5, h6, address'
const OWN = '[data-own-motion]'
const STEP = 0.07 // story seconds from one line to the next
const MAX_DELAY = 0.8
const RISE = 0.95 // a heading line's rise
const FADE = 0.55 // a line of copy's fade and rise
// Percent of its width a heading line drifts by the end of its time. It starts
// at 0, so the lines arrive in line with the copy (centred on 0, the first line
// started 14 px inside the column and the second stuck out past its edge).
const DRIFT = 1.5
const riseEase = gsap.parseEase('power4.out')
const fadeEase = gsap.parseEase('power3.out')
const clamp01 = (v) => Math.min(1, Math.max(0, v))

export function textMotion(root, from, to) {
  if (!root || prefersReducedMotion()) return null
  let parts = []
  let ready = false
  let last = null

  // Reading order: heading lines and lines of copy share one count.
  const build = () => {
    // Read each element's own opacity and transform, not the ones set here.
    parts.forEach((p) => {
      if (p.kind !== 'item') return
      p.el.style.removeProperty('opacity')
      if (p.move) p.el.style.removeProperty('transform')
    })
    parts = []
    let slot = 0
    let dir = 1 // the first line drifts right, into the picture
    const delay = () => Math.min(MAX_DELAY, slot++ * STEP)
    root.querySelectorAll(`${HEADINGS}, ${ITEMS}`).forEach((el) => {
      if (el.closest(OWN)) return
      const split = splits.get(el)
      if (split) {
        split.lines.forEach((line, i) => {
          line.style.transformOrigin = '0% 100%'
          parts.push({ kind: 'line', el: line, mask: split.masks[i], at: delay(), dir })
          dir = -dir
        })
        return
      }
      const outer = el.parentElement?.closest(`${HEADINGS}, ${ITEMS}`)
      if (outer && root.contains(outer)) return
      const style = getComputedStyle(el)
      parts.push({
        kind: 'item',
        el,
        at: delay(),
        base: Number.parseFloat(style.opacity) || 1,
        // Inline text cannot move, and an element placed by its own transform keeps it.
        move: style.display !== 'inline' && style.transform === 'none',
      })
    })
    if (last !== null) update(last)
  }

  const splits = new Map()
  root.querySelectorAll(HEADINGS).forEach((el) => {
    if (el.closest(OWN) || el.querySelector(OWN)) return
    splits.set(el, SplitText.create(el, {
      type: 'lines',
      mask: 'lines',
      autoSplit: true, // splits again after fonts load or the width changes
      onSplit: () => { if (ready) build() },
    }))
  })
  ready = true
  build()

  function update(T) {
    last = T
    // Outside its time the block is hidden; it is set again on the way in.
    if (T < from - 0.05 || T > to + 0.05) return
    const e = T - from
    const life = clamp01((T - from) / Math.max(0.001, to - from))
    for (const p of parts) {
      if (p.kind === 'line') {
        const u = riseEase(clamp01((e - p.at) / RISE))
        p.el.style.transform = `translateY(${(1 - u) * 112}%) rotate(${(1 - u) * 2}deg)`
        if (p.mask) p.mask.style.transform = `translateX(${p.dir * life * DRIFT}%)`
      } else {
        const u = fadeEase(clamp01((e - 0.12 - p.at) / FADE))
        p.el.style.opacity = String(p.base * u)
        if (p.move) p.el.style.transform = u < 1 ? `translateY(${(1 - u) * 18}px)` : ''
      }
    }
  }

  return {
    update,
    revert() {
      parts.forEach((p) => {
        if (p.kind !== 'item') return
        p.el.style.removeProperty('opacity')
        if (p.move) p.el.style.removeProperty('transform')
      })
      splits.forEach((s) => s.revert())
      parts = []
    },
  }
}
