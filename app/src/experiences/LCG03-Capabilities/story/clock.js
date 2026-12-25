// LCG03 + LCG04 · Inside the Codex Micro and the DGX Spark. One clock for both
// groups, 0 to 268 story seconds (LCG04 starts at 136). Scrolling sets it and
// everything on screen is worked out from it, so scrolling back shows the same
// pictures. Numbers: story.json, written by make_story.py.
import { subscribeFrame } from '../../../core/animation/AnimationManager'
import { getGSAP } from '../../../core/animation/GSAPController'
import { scrollToY } from '../../../core/scrolling/LenisProvider'
import { getScrollState } from '../../../core/scrolling/ScrollManager'
import story from './story.json'

export { story }
const VH_PER_SECOND = 26 // scroll length: share of the screen height per story second

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x))
export const mix = (a, b, k) => a + (b - a) * k
export const ss = (a, b, x) => {
  const v = clamp((x - a) / (b - a))
  return v * v * (3 - 2 * v)
}
// Smooth path through [time, value] keys: still at every key, never overshoots.
export const key = (t, ...keys) => {
  if (t <= keys[0][0]) return keys[0][1]
  const i = keys.findIndex(([at]) => at > t)
  if (i < 0) return keys.at(-1)[1]
  const [a, from] = keys[i - 1]
  const [b, to] = keys[i]
  const x = (t - a) / (b - a)
  return mix(from, to, x * x * x * (x * (6 * x - 15) + 10))
}
// The short shiver of metal that has just met metal.
export const hit = (t, at, size = 0.02) => (t < at ? 0 : size * Math.exp(-11 * (t - at)) * Math.cos(46 * (t - at)))
// How far a wheel has turned that starts at `at` and needs `run` seconds to reach speed 1.
export const spin = (t, at, run = 1) => (t < at ? 0 : t < at + run ? (t - at) ** 2 / (2 * run) : t - at - run / 2)
// Repeatable random number, 0 to 1.
export const h1 = (n) => {
  const s = Math.sin(n * 127.1 + 11.7) * 43758.5453
  return s - Math.floor(s)
}

// Smooth path through [time, ...values] keys that never overshoots.
function track(keys) {
  const last = keys.length - 1
  const step = (i) => keys[i + 1][0] - keys[i][0]
  const slopes = keys.map((item, i) => item.slice(1).map((_, j) => {
    if (i === 0 || i === last) return 0
    const a = (keys[i][j + 1] - keys[i - 1][j + 1]) / step(i - 1)
    const b = (keys[i + 1][j + 1] - keys[i][j + 1]) / step(i)
    if (a * b <= 0) return 0
    const w1 = 2 * step(i) + step(i - 1)
    const w2 = step(i) + 2 * step(i - 1)
    return (w1 + w2) / (w1 / a + w2 / b)
  }))
  return (time) => {
    const t = clamp(time, keys[0][0], keys[last][0])
    let i = 0
    while (i < last - 1 && t > keys[i + 1][0]) i += 1
    const h = step(i)
    const s = (t - keys[i][0]) / h
    const s2 = s * s
    const s3 = s2 * s
    return slopes[i].map((m, j) => (2 * s3 - 3 * s2 + 1) * keys[i][j + 1] + (s3 - 2 * s2 + s) * h * m + (3 * s2 - 2 * s3) * keys[i + 1][j + 1] + (s3 - s2) * h * slopes[i + 1][j])
  }
}

// The four places: desk, codex, work (the shared workshop) and dgx.
const SETS = story.sets.map((set) => ({ ...set, cameraAt: track(set.camera) }))
export const setAt = (T) => SETS.find(({ to }) => T < to) ?? SETS.at(-1)
export const cameraAt = (T) => setAt(T).cameraAt(T) // position, target, view angle, lens blur
// 1 while the camera passes through a surface into the next place.
export const veilAt = (T) => Math.max(0, ...SETS.slice(1).map(({ from }) => 1 - ss(0.06, 0.5, Math.abs(T - from))))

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
