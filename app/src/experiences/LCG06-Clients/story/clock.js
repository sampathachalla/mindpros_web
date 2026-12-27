// LCG06 · One clock in story seconds. Scrolling sets it and everything on screen
// is worked out from it, so scrolling back shows the same pictures. A hold is
// extra scroll length on one picture. The times are shared with Blender: story.json
// is a copy of LCG06 _Group/03_Assembly/Film/story_v005.json from its second 3.4 on, after the way in
// from the desk (3.6 seconds), made by pack08.py.
import { subscribeFrame } from '../../../core/animation/AnimationManager'
import { scrollToY } from '../../../core/scrolling/LenisProvider'
import { getScrollState } from '../../../core/scrolling/ScrollManager'
import story from './story.json'

export { story }
const VH_PER_SECOND = 30 // scroll length: share of the screen height per story second

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x))
export const mix = (a, b, k) => a + (b - a) * k
export const ss = (a, b, x) => {
  const v = clamp((x - a) / (b - a))
  return v * v * (3 - 2 * v)
}

export const SCENES = Object.entries(story.scenes).map(([id, [from, to]]) => ({ id, from, to }))

// [story time, scroll length in vh from the start], straight lines in between.
const MARKS = [[0, 0]]
const HOLDS = Object.entries(story.stops).map(([name, T]) => [T, story.holds[name]])
for (const [T, hold] of [...HOLDS, [story.dur, 0]]) {
  const [from, length] = MARKS.at(-1)
  const here = length + (T - from) * VH_PER_SECOND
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
export const clock = { T: 0 }
const listeners = new Set()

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

export const runClock = () => subscribeFrame(tick)

export function onStory(fn) {
  listeners.add(fn)
  fn(clock.T)
  return () => listeners.delete(fn)
}

// Moves the page to a stop, a little into its hold; scrolling goes on from there.
export function goToStop(name) {
  const track = document.getElementById(SCENES[0].id)
  if (!track) return
  const length = lengthTo(story.stops[name]) + story.holds[name] * 0.2
  scrollToY(track.getBoundingClientRect().top + window.scrollY + (length / 100) * window.innerHeight)
}
