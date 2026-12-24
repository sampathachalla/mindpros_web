// LCG09 · how high every key stands and how brightly it is lit at a story time.
import { clamp, h1, spring, ss, story } from './clock'

const { keys, recall } = story
export const KEY = Object.fromEntries(keys.map((k) => [k.id, k]))
export const TOP = 0.69 // where things stand on a key at rest
const ENTER_PRESS = 113.95
const CITY = Object.fromEntries(story.city.map((c) => [c.key, c]))

const dip = (x) => {
  if (x <= -0.06 || x >= 0.45) return 0
  return x < 0 ? ss(-0.06, 0, x) : 1 - ss(0.1, 0.36, x)
}
// Pressing a special key takes us through it into the keyboard. The keys lift off
// the board, its scene plays there, the keys come down: [up from, to, down from, to, how high].
export const DIVE = Object.fromEntries(story.dives.map((d) => [d.id, d]))
const LIFTS = [[33.5, 35.3, 47.3, 48.9, 2.7], ...story.dives.map(({ at }) => [at + 0.1, at + 1.05, at + 3.4, at + 3.9, 1.9])]
const most = (T, height) => LIFTS.reduce((v, [a, b, c, d, h]) => Math.max(v, (height ? h : 1) * ss(a, b, T) * (1 - ss(c, d, T))), 0)
export const inside = (T) => most(T, false) // 0 on top of the keys, 1 in the world inside
export const deckLift = (T) => most(T, true)
// The scene of a key has its own time: it waits for the way in and is over before the way out.
export const sceneTime = (id) => (T) => DIVE[id].at + (T - DIVE[id].at - 0.6) * 1.35
export const enterOpen = (T) => ss(97, 98.6, T) * (1 - ss(113.2, 113.8, T))

// Enter only goes down when the visitor prepared a draft.
export function heightOf(k, T, drafted) {
  let down = 0
  for (const at of k.press) down = Math.max(down, dip(T - at))
  if (k.zone === 4 && drafted) down = Math.max(down, dip(T - ENTER_PRESS))
  let y = -0.15 * down
  if (k.zone === 4) y += 1.18 * enterOpen(T)
  return y
}

function cityHeight(k, T) {
  const c = CITY[k.id]
  if (!c || T < 25 || T > 30) return 0
  return c.h * spring((T - 25.1 - c.i * 0.03) / 1.1) * (1 - ss(28 + c.i * 0.02, 29 + c.i * 0.02, T))
}

function litOf(k, T, form, now) {
  let lit = 0
  for (const at of k.pass) {
    const x = T - at
    if (x > 0) lit = Math.max(lit, Math.min(1, x / 0.2) * (0.1 + 0.75 * Math.exp(-x / 1.1)))
  }
  for (const at of k.press) {
    const x = T - at
    if (x > -0.03) lit = Math.max(lit, Math.min(1, (x + 0.03) / 0.06) * (0.12 + 1.1 * Math.exp(-Math.max(0, x) / 0.6)))
  }
  if (CITY[k.id]) lit = Math.max(lit, 0.5 * ss(25.2, 26, T) * (1 - ss(28, 29.5, T)))
  // From below, light leaks around every key.
  lit = Math.max(lit, (0.3 + 0.25 * h1(k.x * 3.7 + k.z * 9.1)) * inside(T) * (k.zone === 4 ? 0 : 1))
  if (k.zone === 4) {
    lit = 0.75 * ss(95.3, 96.6, T)
    if (form.drafted) {
      if (T > ENTER_PRESS) lit = Math.max(lit, 0.6 + 0.8 * Math.exp(ENTER_PRESS - T))
    } else {
      // Not pressed: it goes quiet, then waits. The one light that moves by itself.
      lit *= 1 - 0.6 * ss(113.8, 115, T)
      lit += ss(123.2, 124.2, T) * (0.35 + 0.35 * Math.sin(now * 2.2))
    }
  } else if (form.drafted && T > ENTER_PRESS) {
    const x = T - ENTER_PRESS - Math.hypot(k.x - KEY.ENTER.x, k.z - KEY.ENTER.z) / 5.5
    if (x > 0) lit = Math.max(lit, Math.min(1, x / 0.12) * (0.32 + 0.8 * Math.exp(-x * 2.2)))
  }
  if (T > 119 && k.zone >= 0 && (k.zone < 4 || form.drafted)) {
    const [at, x0, , z0] = recall[k.zone]
    const x = T - at - Math.hypot(k.x - x0, k.z - z0) * 0.05
    if (x > 0) lit = Math.max(lit, Math.min(1, x / 0.15) * (0.7 + 0.6 * Math.exp(-x * 2)))
  }
  // Writing the message: a few letters answer softly.
  const since = now - form.typedAt
  if (k.zone === 0 && since < 2 && h1(form.typed * 3.1 + k.x * 9.7 + k.z * 5.3) > 0.88) lit = Math.max(lit, 0.6 * Math.exp(-since / 0.4))
  return clamp(lit, 0, 1.6)
}

// Fills [height, light] for every key, and the height of its tower.
export function placeKeys(T, form, now, places, towers) {
  keys.forEach((k, i) => {
    towers[i] = cityHeight(k, T)
    places[i * 2] = heightOf(k, T, form.drafted) + towers[i]
    places[i * 2 + 1] = litOf(k, T, form, now)
  })
}
