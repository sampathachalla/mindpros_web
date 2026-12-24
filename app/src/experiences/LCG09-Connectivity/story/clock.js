// LCG09 · The Communication Keyboard. One clock, 0 to 128 story seconds.
// Scrolling sets it and everything on screen is worked out from it, so scrolling
// back shows the same pictures. Numbers: story.json, written by make_story.py.
import { subscribeFrame } from '../../../core/animation/AnimationManager'
import { getGSAP } from '../../../core/animation/GSAPController'
import { scrollToY } from '../../../core/scrolling/LenisProvider'
import { getScrollState } from '../../../core/scrolling/ScrollManager'
import story from './story.json'

export { story }
const VH_PER_SECOND = 26 // scroll length: share of the screen height per story second
const DIVE_VH = 52 // slower on the way in and out of the keyboard
const INSIDE_VH = 34
const HOLD_VH = 150 // the form is open and the story waits
export const [HOLD, RESUME] = story.hold
export const FORM_AT = HOLD + 1

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x))
export const mix = (a, b, k) => a + (b - a) * k
export const ss = (a, b, x) => {
  const v = clamp((x - a) / (b - a))
  return v * v * (3 - 2 * v)
}
export const ease = (x) => 1 - (1 - clamp(x)) ** 3
// A mechanical settle: a little past the end, then still.
export const spring = (x) => (x <= 0 ? 0 : 1 - Math.exp(-6.5 * x) * Math.cos(9 * x))
export const pop = (t, from, to, d = 0.45) => spring((t - from) / (d * 1.6)) * (1 - ss(to - d, to, t))
// The guide's repeatable random number, 0 to 1.
export const h1 = (n) => {
  const s = Math.sin(n * 127.1 + 11.7) * 43758.5453
  return s - Math.floor(s)
}

// Smooth path through [time, ...values] keys that never overshoots (the guide's pch).
function track(keys) {
  const last = keys.length - 1
  const step = (i) => keys[i + 1][0] - keys[i][0]
  const slopes = keys.map((key, i) => key.slice(1).map((_, j) => {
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

export const cameraAt = track(story.camera) // position, target, aperture, field of view
export const signalAt = track(story.route)
const levels = { room: track(story.room), signal: track(story.signal), size: track(story.size) }
export const level = (name, T) => levels[name](T)[0]

export const SCENES = Object.entries(story.scenes).map(([id, [from, to]]) => ({ id, from, to }))

const pace = (T) => {
  if (story.dives.some(({ at }) => T >= at - 0.6 && T < at + 1.1)) return DIVE_VH
  return story.dives.some(({ at }) => T >= at && T < at + 3.4) ? INSIDE_VH : VH_PER_SECOND
}
// [story time, scroll length in vh from the start], straight lines in between.
const MARKS = []
for (const T of [0, HOLD, RESUME, story.dur, ...story.dives.flatMap(({ at }) => [at - 0.6, at + 1.1, at + 3.4])].sort((a, b) => a - b)) {
  const [from, length] = MARKS.at(-1) ?? [0, 0]
  MARKS.push([T, length + (from === HOLD ? HOLD_VH : (T - from) * pace((from + T) / 2))])
}
const lookUp = (v, a, b) => {
  const i = MARKS.findIndex((m, n) => n > 0 && m[a] >= v)
  const [p, q] = [MARKS.at(i < 0 ? -2 : i - 1), MARKS.at(i)]
  return mix(p[b], q[b], clamp((v - p[a]) / (q[a] - p[a])))
}

// Scroll length in vh from the start of the story to time T.
const lengthTo = (T) => lookUp(clamp(T, 0, story.dur), 0, 1)
export const sceneLength = ({ from, to }) => lengthTo(to) - lengthTo(from)

function timeAt({ from, to }, progress) {
  return lookUp(lengthTo(from) + progress * sceneLength({ from, to }), 1, 0)
}

// The one source of truth. T follows the scroll with a little weight.
export const clock = { T: 0 }
const listeners = new Set()
let running = 0
let off = null

function tick(_, ms) {
  let goal = 0
  for (const scene of SCENES) {
    const { progress } = getScrollState(scene.id)
    if (progress > 0) goal = timeAt(scene, progress)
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
  const scene = SCENES.find((s) => T <= s.to) ?? SCENES.at(-1)
  const trigger = getGSAP().ScrollTrigger.getById(`scene:${scene.id}`)
  if (!trigger) return false
  scrollToY(mix(trigger.start, trigger.end, (lengthTo(T) - lengthTo(scene.from)) / sceneLength(scene)), { immediate: true })
  return true
}

// Moves the page to a story time. False when there is no scroll story (still pages).
export function goTo(T) {
  stopPlaying?.()
  return jump(T)
}

// Plays the page itself, one story second per second, slower through the keys. Any wheel, touch or arrow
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
    T = Math.min(to, T + (Math.min(100, ms) / 1000) * (VH_PER_SECOND / pace(T)))
    jump(T)
    if (T >= to) stop()
  })
  window.addEventListener('wheel', stop, { passive: true })
  window.addEventListener('touchmove', stop, { passive: true })
  window.addEventListener('keydown', onKey)
  stopPlaying = stop
  return stop
}
