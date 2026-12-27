// LCG07 · The World Within. Two clocks: story time T (0 to 88 s, what the
// visitor sees) and scene time t (0 to 51 s, what moves the world). Scrolling
// sets T; everything on screen is worked out from T, so scrolling back shows
// the same pictures. Numbers: story.json, written by build_world.py.
import { subscribeFrame } from '../../../core/animation/AnimationManager'
import { getGSAP } from '../../../core/animation/GSAPController'
import { scrollToY } from '../../../core/scrolling/LenisProvider'
import { getScrollState } from '../../../core/scrolling/ScrollManager'
import story from './story.json'

export { story }
export const VH_PER_SECOND = 40 // scroll length: share of the screen height per story second

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x))
export const ss = (a, b, x) => {
  const v = clamp((x - a) / (b - a))
  return v * v * (3 - 2 * v)
}
export const mix = (a, b, k) => a + (b - a) * k

// Smooth path through [time, ...values] keys that never overshoots.
function track(keys) {
  const last = keys.length - 1
  const dim = keys[0].length - 1
  const tan = keys.map((k, i) => {
    if (i === 0 || i === last) return Array(dim).fill(0)
    const d0 = k[0] - keys[i - 1][0]
    const d1 = keys[i + 1][0] - k[0]
    return Array.from({ length: dim }, (_, j) => {
      const p = (k[j + 1] - keys[i - 1][j + 1]) / d0
      const q = (keys[i + 1][j + 1] - k[j + 1]) / d1
      if (p * q <= 0) return 0
      const m = (p * d1 + q * d0) / (d0 + d1)
      return Math.sign(m) * Math.min(Math.abs(m), 2.6 * Math.min(Math.abs(p), Math.abs(q)))
    })
  })
  return (time) => {
    const t = clamp(time, keys[0][0], keys[last][0])
    let i = 0
    while (i < last - 1 && t > keys[i + 1][0]) i += 1
    const a = keys[i]
    const b = keys[i + 1]
    const h = b[0] - a[0]
    const s = (t - a[0]) / h
    const s2 = s * s
    const s3 = s2 * s
    return tan[i].map((m, j) => (2 * s3 - 3 * s2 + 1) * a[j + 1] + (s3 - 2 * s2 + s) * h * m + (3 * s2 - 2 * s3) * b[j + 1] + (s3 - s2) * h * tan[i + 1][j])
  }
}

const warpTrack = track(story.w0)
export const warp = (T) => warpTrack(T)[0]
export const cameraB = track(story.camB) // district to credentials
export const cameraC = track(story.camC) // delivery to reveal

// Scene times where the view changes.
export const CUT = { pixels: 5.55, city: 6.8, table: 29.8, desk: 44.3 }

export const SCENES = Object.entries(story.scenes).map(([id, [from, to]]) => ({ id, from, to }))

// [story time, scroll length in vh]: the world waits on one picture while a
// short text is read: contract, credentials, delivery, its four steps, ending.
const HOLDS = [[24, 60], [28.6, 0], [36.2, 0], [45.2, 75], [47.1, 75], [49, 75], [51.8, 70], [57.6, 60], [62.2, 70], [66.2, 70], [70.2, 70], [74.3, 70], [84, 60]]
// The camera stands almost still beside the chip here, the contract has been read already: a short way for these seconds.
const QUICK = { from: 28.6, vhPerSecond: 5 }
// [story time, scroll length in vh from the start], straight lines in between.
const MARKS = [[0, 0]]
for (const [T, hold] of [...HOLDS, [story.dur, 0]]) {
  const [from, length] = MARKS.at(-1)
  const here = length + (T - from) * (from === QUICK.from ? QUICK.vhPerSecond : VH_PER_SECOND)
  MARKS.push([T, here])
  if (hold) MARKS.push([T, here + hold])
}
const lookUp = (v, a, b) => {
  const i = MARKS.findIndex((m, n) => n > 0 && m[a] >= v)
  const [p, q] = [MARKS.at(i < 0 ? -2 : i - 1), MARKS.at(i)]
  return q[a] === p[a] ? q[b] : mix(p[b], q[b], clamp((v - p[a]) / (q[a] - p[a])))
}
export const lengthTo = (T) => lookUp(clamp(T, 0, story.dur), 0, 1)
export const sceneLength = ({ from, to }) => lengthTo(to) - lengthTo(from)
export const timeAt = (scene, progress) => lookUp(lengthTo(scene.from) + progress * sceneLength(scene), 1, 0)

// The one source of truth. T follows the scroll with a little weight.
export const clock = { T: 0, t: 0 }
const listeners = new Set()
let running = 0
let off = null

function target() {
  let T = 0
  for (const scene of SCENES) {
    const { progress } = getScrollState(scene.id)
    if (progress > 0) T = timeAt(scene, progress)
  }
  return T
}

function tick(_, ms) {
  const goal = target()
  const k = 1 - Math.exp(-Math.min(100, ms) * 0.007)
  // A jump to another scene cuts; it does not fly through the story.
  const gap = Math.abs(goal - clock.T)
  const next = gap < 0.002 || gap > 4 ? goal : clock.T + (goal - clock.T) * k
  if (next === clock.T) return
  clock.T = next
  clock.t = warp(next)
  listeners.forEach((fn) => fn(next, clock.t))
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
  fn(clock.T, clock.t)
  return () => listeners.delete(fn)
}

// Moves the page to a story time.
export function goTo(T, options) {
  const scene = SCENES.find((s) => T <= s.to) ?? SCENES.at(-1)
  const trigger = getGSAP().ScrollTrigger.getById(`scene:${scene.id}`)
  if (trigger) scrollToY(mix(trigger.start, trigger.end, clamp((lengthTo(T) - lengthTo(scene.from)) / sceneLength(scene))), options)
}

// The guide's seeded generator: same seed, same layout.
export function rng(seed) {
  let s = seed
  return () => {
    s = (s + 0x6d2b79f5) | 0
    let v = Math.imul(s ^ (s >>> 15), 1 | s)
    v = (v + Math.imul(v ^ (v >>> 7), 61 | v)) ^ v
    return ((v ^ (v >>> 14)) >>> 0) / 4294967296
  }
}

// Position on a gold path, h = 0..1 along its length.
export function along(path, h) {
  const x = clamp(h) * (path.length - 1)
  const i = Math.min(path.length - 2, Math.floor(x))
  return [0, 1, 2].map((j) => mix(path[i][j], path[i + 1][j], x - i))
}
