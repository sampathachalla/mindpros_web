// LCG03 + LCG04 · Inside the Codex Micro and the DGX Spark. One clock for both
// groups, 0 to 312 story seconds (LCG04 starts at 180). Scrolling sets it and
// everything on screen is worked out from it, so scrolling back shows the same
// pictures. Numbers: story.json.
import { subscribeFrame } from '../../../core/animation/AnimationManager'
import { getGSAP } from '../../../core/animation/GSAPController'
import { scrollToY } from '../../../core/scrolling/LenisProvider'
import { getScrollState } from '../../../core/scrolling/ScrollManager'
import { CUTS } from './film'
import story from './story.json'

export { story }
const VH_PER_SECOND = 26 // scroll length: share of the screen height per story second

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x))
export const mix = (a, b, k) => a + (b - a) * k
export const ss = (a, b, x) => {
  const v = clamp((x - a) / (b - a))
  return v * v * (3 - 2 * v)
}

// 1 while the picture cuts from one place to the next.
export const veilAt = (T) => Math.max(0, ...CUTS.map((from) => 1 - ss(0.05, 0.4, Math.abs(T - from))))

export const SCENES = Object.entries(story.scenes).map(([id, [from, to]]) => ({ id, from, to }))
export const sceneLength = ({ from, to }) => (to - from) * VH_PER_SECOND

// The one source of truth. T follows the scroll with a little weight.
export const clock = { T: 0 }
const listeners = new Set()
let running = 0
let off = null

function tick(_, ms) {
  let goal = 0
  for (const { id, from, to } of SCENES) {
    const { progress } = getScrollState(id)
    if (progress > 0) goal = mix(from, to, progress)
  }
  // A jump to another scene cuts; it does not fly through the story.
  const gap = Math.abs(goal - clock.T)
  const next = gap < 0.002 || gap > 4 ? goal : mix(clock.T, goal, 1 - Math.exp(-Math.min(100, ms) * 0.007))
  if (next === clock.T) return
  clock.T = next
  listeners.forEach((fn) => fn(next))
}

export function runClock() {
  running += 1
  off ??= subscribeFrame(tick)
  return () => {
    running -= 1
    if (running > 0) return
    off()
    off = null
  }
}

export function onStory(fn) {
  listeners.add(fn)
  fn(clock.T)
  return () => listeners.delete(fn)
}

let stopPlaying = null

function jump(T) {
  const scene = SCENES.find((s) => T < s.to) ?? SCENES.at(-1)
  const trigger = getGSAP().ScrollTrigger.getById(`scene:${scene.id}`)
  if (!trigger) return false
  scrollToY(mix(trigger.start, trigger.end, clamp((T - scene.from) / (scene.to - scene.from), 0.0005, 1)), { immediate: true })
  return true
}

// Moves the page to a story time. False when there is no scroll story (still pages).
export function goTo(T) {
  stopPlaying?.()
  return jump(T)
}

// Plays the page itself, one story second per second. Any wheel, touch or arrow
// key stops it, so the visitor always has the scroll. Returns a stop function.
const KEYS = ['ArrowDown', 'ArrowUp', 'PageDown', 'PageUp', 'Home', 'End']
export function play(from, to, onEnd) {
  stopPlaying?.()
  let T = from
  let unsubscribe = null
  const stop = () => {
    if (!unsubscribe) return
    unsubscribe()
    unsubscribe = null
    stopPlaying = null
    window.removeEventListener('wheel', stop)
    window.removeEventListener('touchmove', stop)
    window.removeEventListener('keydown', onKey)
    onEnd?.()
  }
  function onKey(e) {
    if (KEYS.includes(e.key)) stop()
  }
  unsubscribe = subscribeFrame((_, ms) => {
    T = Math.min(to, T + Math.min(100, ms) / 1000)
    jump(T)
    if (T >= to) stop()
  })
  window.addEventListener('wheel', stop, { passive: true })
  window.addEventListener('touchmove', stop, { passive: true })
  window.addEventListener('keydown', onKey)
  stopPlaying = stop
  return stop
}
