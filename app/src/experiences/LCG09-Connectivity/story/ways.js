// LCG09 · what a click on the keyboard does: it goes into that key and plays its
// scene up to the point where the visitor can read. Every scene works alone.
import { clock, goTo, play, stopPlay } from './clock'
import { film } from './picture'

const then = (from, to, pause) => { if (goTo(from)) play(from, to, undefined, 1, pause) }

// The four contact channels play one after the other, with time to read each, up to the list of all four.
export const LIST = 36.5
const READ = 1.5
export const showChannels = () => then(25, LIST, READ)
// The other sections from their first picture to their last text, also for the header (phase00/SectionNav.jsx).
// From the header the map starts a moment later, when the text of the opening is gone.
export const showPresence = (from = 11.45) => then(from, 22)
export const showForm = () => then(53, 57)

export const ITEMS = {
  SPACE: { name: 'Global presence', open: () => showPresence(11) },
  F1: { name: 'Phone', open: showChannels },
  F2: { name: 'Email', open: () => straight(2, 29) },
  F3: { name: 'Government', open: () => straight(3, 31) },
  F4: { name: 'Talent', open: () => straight(4, 33) },
  NUM1: { name: 'Outcome', open: () => then(39, 42.8) },
  NUM2: { name: 'Capability', open: () => dive(43, 44.8) },
  NUM3: { name: 'Timing', open: () => dive(45, 46.8) },
  NUM4: { name: 'Constraints', open: () => dive(47, 48.6) },
  NUMPLUS: { name: 'Complete checklist', open: () => dive(48.75, 50.7) },
  ENTER: { name: 'Contact form', open: showForm },
}

// F2, F3 and F4 have their own short way from the keyboard; the channels after them follow.
function straight(n, from) {
  stopPlay()
  const show = () => then(from, LIST, READ)
  if (film.clip) film.clip(n, show)
  else show()
}

// Between the keys of the number pad, then directly to one mechanism.
function dive(from, to) {
  if (goTo(39)) play(39, 40.45, (done) => done && then(from, to), 1.9)
}

// Back to the whole keyboard, by the way out of the scene.
export function back() {
  const { T } = clock
  if (T < 11.5) return
  if (T < 16) play(T, 11, undefined, 3)
  else if (T < 25) then(Math.max(T, 22), 24.98)
  else if (T < 29) play(T, 25, undefined, 3)
  else if (T < 39) play(T, 38.98, undefined, T < 36 ? 3 : 1.5)
  else if (T < 41) play(T, 39, undefined, 2)
  else if (T < 53) then(Math.max(T, 50.8), 52.98)
  else if (T < 55) play(T, 53, undefined, 2)
  else then(Math.max(T, 59), 60.98)
}

// The whole keyboard stands still in the picture: its keys can be chosen.
export const resting = (T) => (T > 2 && T < 11.05) || [25, 39, 53].some((at) => Math.abs(T - at) < 0.06) || (T > 60.9 && T < 62.1)
