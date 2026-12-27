// The text reveal of the whole site (text_style.md, section 5). The scroll
// decides WHEN a text comes; the reveal itself then plays in real time, so it
// is seen however fast the visitor scrolls:
//   the label above a title is wiped in from the left,
//   the title rises word by word from behind a hidden edge,
//   a paragraph follows line by line, then lists, links and buttons.
// Then everything stands still to be read. Leaving follows the scroll.
//
// textMotion()  the film sections (LCG03, 04, 06, 07, 08, 09), through Cue.jsx
// sceneReveal() the scenes inside the PC, through useSceneText.js
//
// A heading with a link or button inside is not split: a split hides what is
// inside it from screen readers. An element with its own timing carries
// data-own-motion: it is left alone, and a heading holding one is not split.
import gsap from 'gsap'
import { SplitText } from 'gsap/SplitText'
import { isTravelling, onTravelEnd } from '../scrolling/Travel'
import { prefersReducedMotion } from './GSAPController'

gsap.registerPlugin(SplitText)

const HEADINGS = 'h1, h2, h3'
const ITEMS = 'p, li, button, a, img, label, input, textarea, select, dt, dd, h4, h5, h6, address, strong, span'
const OWN = '[data-own-motion]'
const TAIL = '0.16em' // room in the mask for the lower parts of g, p and y
const LATEST = 0.8 // seconds: the last part starts by then, a long text moves closer together
const LEAD_IN = 0.1 // story seconds into its time before a text starts
const clamp01 = (v) => Math.min(1, Math.max(0, v))

const wipe = (tl, el, at) => tl.fromTo(el,
  { clipPath: 'inset(-30% 100% -30% -10%)' },
  { clipPath: 'inset(-30% -10% -30% -10%)', duration: 0.8, ease: 'power3.inOut' }, at)
const words = (tl, els, at) => tl.fromTo(els,
  { yPercent: 125, opacity: 0 },
  { yPercent: 0, opacity: 1, duration: 0.9, ease: 'power4.out', stagger: 0.06 }, at)
const lines = (tl, els, at) => tl.fromTo(els,
  { opacity: 0, y: 22 },
  { opacity: 1, y: 0, duration: 0.8, ease: 'power3.out', stagger: 0.09 }, at)
const item = (tl, el, at, base = 1, move = true) => tl.fromTo(el,
  { opacity: 0, ...(move && { y: 22 }) },
  { opacity: base, ...(move && { y: 0 }), duration: 0.8, ease: 'power3.out' }, at)

// Puts the parts of a text on a timeline in reading order.
function compose(tl, parts) {
  let at = 0
  const starts = parts.map(({ kind, el }) => {
    const start = at
    at += { label: 0.2, words: el.length * 0.06 + 0.2, lines: el.length * 0.09 + 0.06 }[kind] ?? 0.1
    return start
  })
  const pace = Math.min(1, LATEST / (starts.at(-1) || 1))
  parts.forEach(({ kind, el, base, move }, i) => {
    const start = starts[i] * pace
    if (kind === 'label') wipe(tl, el, start)
    else if (kind === 'words') words(tl, el, start)
    else if (kind === 'lines') lines(tl, el, start)
    else item(tl, el, start, base, move)
  })
}

// root: the text block, shade: the dark area behind it, from and to: story times.
// Returns { update(T), revert() }, or null with reduced motion; the caller then
// keeps its plain fade.
export function textMotion(root, from, to, shade) {
  if (!root || prefersReducedMotion()) return null
  const back = { v: 0 }
  const out = Math.min(0.45, (to - from) * 0.25)
  let tl = null
  let ready = false
  let last = -Infinity
  let near = false // the block is on screen, not only its story time
  let inside = false
  let touched = []

  const paint = () => {
    const k = clamp01((to - last) / out)
    root.style.opacity = inside ? k : 0
    root.style.visibility = inside && k > 0.01 ? 'visible' : 'hidden'
    if (shade) shade.style.opacity = inside ? k * back.v : 0
  }

  const splits = new Map()
  const build = () => {
    const progress = tl ? tl.progress() : 0
    tl?.kill()
    gsap.set(touched, { clearProps: 'opacity,transform,clipPath' })
    const parts = []
    let titled = false
    root.querySelectorAll(`${HEADINGS}, ${ITEMS}`).forEach((el) => {
      if (el.closest(OWN)) return
      const heading = el.matches(HEADINGS)
      const first = !titled && !heading
      titled ||= heading
      const split = splits.get(el)
      if (split && heading) {
        split.masks.forEach((mask) => {
          mask.style.paddingBottom = TAIL
          mask.style.marginBottom = `-${TAIL}`
        })
        parts.push({ kind: 'words', el: split.words })
        return
      }
      if (split) {
        parts.push({ kind: 'lines', el: split.lines })
        return
      }
      const outer = el.parentElement?.closest(`${HEADINGS}, ${ITEMS}`)
      if (outer && root.contains(outer)) return
      const style = getComputedStyle(el)
      // Inline text cannot move, and an element placed by its own transform keeps it.
      const move = style.display !== 'inline' && style.transform === 'none'
      if (first && el.matches('p') && root.querySelector(HEADINGS)) parts.push({ kind: 'label', el })
      else parts.push({ kind: 'item', el, move, base: Number.parseFloat(style.opacity) || 1 })
    })
    touched = parts.filter(({ kind }) => kind === 'item' || kind === 'label').map(({ el }) => el)
    tl = gsap.timeline({ paused: true, onUpdate: paint })
      .fromTo(back, { v: 0 }, { v: 1, duration: 0.6, ease: 'power2.out' }, 0)
    compose(tl, parts)
    tl.progress(progress)
    if (inside) tl.play()
  }

  let seenTitle = false
  let queued = false
  root.querySelectorAll(`${HEADINGS}, p`).forEach((el) => {
    const heading = el.matches(HEADINGS)
    const label = !heading && !seenTitle // stays whole, it is wiped in
    seenTitle ||= heading
    if (label || el.closest(OWN)) return
    if (heading ? el.querySelector(`${OWN}, a, button`) : el.childElementCount || el.closest('li')) return
    splits.set(el, SplitText.create(el, {
      type: heading ? 'lines, words' : 'lines',
      ...(heading ? { mask: 'lines' } : { aria: 'none' }),
      autoSplit: true, // splits again after fonts load or the width changes
      // Several texts split again at the same moment (a pin lets go, the width changes):
      // the motion is built once after all of them, not once after each.
      onSplit: () => {
        if (!ready || queued) return
        queued = true
        queueMicrotask(() => { queued = false; if (ready) build() })
      },
    }))
  })
  ready = true
  build()

  const check = () => {
    const now = near && last >= from + LEAD_IN && last < to && (inside || !isTravelling())
    if (now !== inside) {
      inside = now
      if (inside) tl.restart()
      else tl.pause(0)
    }
    paint()
  }
  const watcher = new IntersectionObserver(([entry]) => {
    near = entry.isIntersecting
    check()
  }, { rootMargin: from < 0 ? '0px 0px -20% 0px' : '0px' }) // a text that is due before its section arrives waits until it is well on screen
  watcher.observe(root)
  const offTravel = onTravelEnd(check)

  return {
    update(T) {
      last = T
      check()
    },
    revert() {
      ready = false
      offTravel()
      watcher.disconnect()
      tl.kill()
      gsap.set(touched, { clearProps: 'opacity,transform,clipPath' })
      splits.forEach((s) => s.revert())
    },
  }
}

// A scene inside the PC: its title stands in [data-line] masks already.
// label: selector of the line above the title, rest: selectors that follow it.
// from and to: the part of the scene's scroll in which the text is on screen.
// carry() may return { at, pace }: the text has already run that far elsewhere, at that speed.
export function sceneReveal(scope, { from, to, label, rest, carry }) {
  const q = gsap.utils.selector(scope)
  const split = SplitText.create(q('[data-line]'), { type: 'words', tag: 'span', aria: 'none' })
  gsap.set(split.words, { display: 'inline-block' }) // inline text cannot move
  const tl = gsap.timeline({ paused: true })
  compose(tl, [
    ...(label ? q(label) : []).map((el) => ({ kind: 'label', el })),
    { kind: 'words', el: split.words },
    ...rest.flatMap((selector) => q(selector)).map((el) => ({ kind: 'item', el, move: getComputedStyle(el).transform === 'none' })),
  ])
  let inside = false
  let last = -1
  const update = (p) => {
    last = p
    const now = p >= from && p < to && (inside || !isTravelling())
    if (now === inside) return
    inside = now
    if (inside) {
      const { at = null, pace = 1 } = carry?.() ?? {}
      if (at !== null) tl.time(at)
      tl.timeScale(pace).play()
    } else if (p < from) tl.timeScale(2.5).reverse()
    else tl.pause(0)
  }
  const offTravel = onTravelEnd(() => update(last))
  return {
    update,
    revert() {
      offTravel()
      tl.kill()
      split.revert()
    },
  }
}