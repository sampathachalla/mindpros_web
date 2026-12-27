// LCG09 · The Communication Keyboard. One clock, 0 to 66 story seconds.
// Scrolling sets it and everything on screen is worked out from it, so scrolling
// back shows the same pictures. A hold is extra scroll length on one picture.
import { subscribeFrame } from '../../../core/animation/AnimationManager'
import { getGSAP } from '../../../core/animation/GSAPController'
import { scrollToY } from '../../../core/scrolling/LenisProvider'
import { getScrollState } from '../../../core/scrolling/ScrollManager'
import story from './story.json'

export { story }
const VH_PER_SECOND = 40 // scroll length: share of the screen height per story second
const OPENING = [3, 10.95, 12] // the opening text on the still keyboard: from, to, and its shorter scroll length
export const FORM_AT = 57 // the form is open and the story waits
export const REST = 61.5 // the whole keyboard, before the way back to the desk

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x))
export const mix = (a, b, k) => a + (b - a) * k
export const ss = (a, b, x) => {
  const v = clamp((x - a) / (b - a))
  return v * v * (3 - 2 * v)
}

export const SCENES = Object.entries(story.scenes).map(([id, [from, to]]) => ({ id, from, to }))

// [story time, scroll length in vh from the start], straight lines in between.
const MARKS = [[0, 0]]
for (const [T, hold] of [[OPENING[0], 0], ...story.holds, [story.dur, 0]]) {
  const [from, length] = MARKS.at(-1)
  const here = length + (T - from) * (T === OPENING[1] ? OPENING[2] : VH_PER_SECOND)
  MARKS.push([T, here])
  if (hold) MARKS.push([T, here + hold])
}
const lookUp = (v, a, b) => {
  const i = MARKS.findIndex((m, n) => n > 0 && m[a] >= v)
  const [p, q] = [MARKS.at(i < 0 ? -2 : i - 1), MARKS.at(i)]
  return q[a] === p[a] ? q[b] : mix(p[b], q[b], clamp((v - p[a]) / (q[a] - p[a])))
}

// Scroll length in vh from the start of the story to time T; a hold is entered a little way in.
export const lengthTo = (T) => lookUp(clamp(T, 0, story.dur), 0, 1) + (story.holds.some(([at]) => at === T) ? 6 : 0)
export const sceneLength = ({ from, to }) => lengthTo(to) - lengthTo(from)
export const timeAt = (scene, progress) => lookUp(lengthTo(scene.from) + progress * sceneLength(scene), 1, 0)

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
  const next = gap < 0.002 || gap > 2.5 ? goal : mix(clock.T, goal, 1 - Math.exp(-Math.min(100, ms) * 0.009))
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
  scrollToY(mix(trigger.start, trigger.end, clamp((lengthTo(T) - lengthTo(scene.from)) / sceneLength(scene), 0.0005, 1)), { immediate: true })
  return true
}

export function stopPlay() {
  stopPlaying?.()
}

// Moves the page to a story time. False when there is no scroll story (still pages).
export function goTo(T) {
  stopPlay()
  return jump(T)
}

// Plays the page itself, forwards or backwards. Any wheel, touch, click or scroll key
// stops it, so the visitor always has the scroll. onEnd(done): done is false when it was stopped.
// pause: seconds to stand still at every hold on the way (forwards only), to read its text.
const KEYS = ['Enter', ' ', 'ArrowDown', 'ArrowUp', 'PageDown', 'PageUp', 'Home', 'End']
export function play(from, to, onEnd, speed = 1, pause = 0) {
  stopPlay()
  let T = from
  let unsubscribe = null
  const way = Math.sign(to - from) || 1
  const stops = pause ? story.holds.map(([at]) => at).filter((at) => at > from && at < to) : []
  let rest = 0
  const finish = (done) => {
    if (!unsubscribe) return
    unsubscribe()
    unsubscribe = null
    stopPlaying = null
    window.removeEventListener('wheel', stop)
    window.removeEventListener('pointerdown', stop, true)
    window.removeEventListener('touchmove', stop)
    window.removeEventListener('keydown', onKey)
    onEnd?.(done)
  }
  function stop() {
    finish(false)
  }
  function onKey(e) {
    if (KEYS.includes(e.key)) stop()
  }
  unsubscribe = subscribeFrame((_, ms) => {
    const seconds = Math.min(100, ms) / 1000
    if (rest > 0) {
      rest -= seconds
      return
    }
    T += way * speed * seconds
    if (T >= stops[0]) {
      T = stops.shift()
      rest = pause
    }
    if ((to - T) * way <= 0) T = to
    jump(T)
    if (T === to) finish(true)
  })
  window.addEventListener('wheel', stop, { passive: true })
  window.addEventListener('pointerdown', stop, true)
  window.addEventListener('touchmove', stop, { passive: true })
  window.addEventListener('keydown', onKey)
  stopPlaying = stop
  return stop
}
