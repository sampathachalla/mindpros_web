// BUILD · The rules of swiping, without the page (swipe.js): what one swipe is, how swipes are
// stacked, and how fast the page moves. Times are in ms, lengths in px.

const PAUSE = 150 // without wheel signals: the next one is a new swipe
const HELD = 350 // a wheel that keeps turning, or a key held down, counts as a swipe this often
const NOTCH = 80 // px: one click of a mouse wheel; the fading end of a touchpad swipe is smaller
export const RANGE = 800 // swipes closer together than this are one movement: no stops, at double speed
const FAST = 2
const AHEAD = 3 // places a movement may lie ahead, so the page rests soon after the last swipe
const HOLD = 350 // rest between two steps when a later swipe is waiting
const RAMP = 0.6 // seconds to come to rest
const START = 0.3 // seconds to reach full speed

// Seconds of one step at normal speed: longer for a longer way, so the films play at about the same speed.
const secondsFor = (screens) => Math.min(6.5, Math.max(1.4, 0.6 + 1.3 * screens))

// One swipe or one turn of the wheel sends many signals: they grow, then fade out. Returns
// a function that says of each signal whether a new swipe starts with it.
export function swipeReader() {
  let time = -Infinity
  let started = -Infinity
  let top = 0
  let low = 0
  let sign = 0
  return (delta, now) => {
    const size = Math.abs(delta)
    if (size < 4) return false
    const fading = low < top * 0.6
    const fresh = now - time > PAUSE
      || Math.sign(delta) !== sign
      || (fading && size > low * 2 + 10) // the fingers are back before the last swipe has faded out
      || (size >= NOTCH && size >= low && now - started >= HELD)
    if (fresh) {
      started = now
      top = size
      low = size
    } else if (size > top) {
      top = size
      low = size
    } else low = Math.min(low, size)
    time = now
    sign = Math.sign(delta)
    return fresh
  }
}

export const heldLongEnough = (last, now) => now - last >= HELD

const nextPlace = (places, y, direction) => (direction > 0
  ? places.findIndex((place) => place > y + 8)
  : places.findLastIndex((place) => place < y - 8))

// A movement: { places, y, v, direction, goal (index of the place where it rests), fast, waiting, hold }.
// Adds a swipe to it, or starts one. gap: ms since the swipe before. Returns null when there is nowhere to go.
export function addSwipe(run, { direction, gap, places, y }) {
  const quick = gap < RANGE
  if (!run || run.direction !== direction) {
    const goal = nextPlace(places, y, direction)
    if (goal < 0) return run
    // Turning round, the page slows down first and then goes the other way.
    return { places, y, v: run?.v ?? 0, direction, goal, fast: Boolean(!run && quick), waiting: false, hold: 0 }
  }
  if (!quick) return { ...run, waiting: true }
  const first = nextPlace(run.places, run.y, direction)
  const furthest = (first < 0 ? run.goal : first) + direction * (AHEAD - 1)
  const wanted = run.goal + direction * (run.waiting ? 2 : 1)
  const goal = direction > 0
    ? Math.max(run.goal, Math.min(wanted, furthest, run.places.length - 1))
    : Math.min(run.goal, Math.max(wanted, furthest, 0))
  return { ...run, goal, fast: true, waiting: false, hold: 0 }
}

// Moves on by dt ms. view: the height of the screen. Changes run; returns true when it has come to rest for good.
export function advance(run, dt, view) {
  if (run.hold > 0) {
    run.hold -= dt
    return false
  }
  const { places, direction } = run
  const target = places[run.goal]
  const left = (target - run.y) * direction
  // The step the page is in sets the speed.
  const ahead = places.findIndex((place) => place > run.y + (direction > 0 ? 0.5 : -0.5))
  const from = places[Math.max(0, ahead - 1)]
  const length = Math.max(1, (ahead > 0 ? places[ahead] : target) - from)
  const cruise = (length / (secondsFor(length / view) - (START + RAMP) / 2)) * (run.fast ? FAST : 1)
  const push = cruise / START
  const brake = cruise / RAMP
  const s = dt / 1000

  let speed = run.v * direction // below zero while it still turns round
  speed = speed < cruise ? Math.min(cruise, speed + push * s) : Math.max(cruise, speed - brake * s)
  speed = Math.min(speed, Math.sqrt(2 * brake * Math.max(0, left))) // comes to rest exactly at the goal
  run.v = speed * direction
  run.y += run.v * s
  if (left - speed * s > 0.5) return false

  run.y = target
  run.v = 0
  run.fast = false
  const next = run.goal + direction
  if (!run.waiting || next < 0 || next >= places.length) return true
  run.waiting = false
  run.goal = next
  run.hold = HOLD
  return false
}
