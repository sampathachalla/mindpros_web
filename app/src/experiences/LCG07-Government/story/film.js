// LCG07 · the pictures of the film: 15 per story second, rendered in Blender
// (production: LCG07 _Group/03_Assembly/Film). Where they are, where the film
// cuts, and where a point of the world stands in a picture.
import { fitRect } from '../../../core/responsive/ViewportManager'
import { cameraC, cameraB, clamp, CUT, mix, ss, story, warp } from './clock'
import ports from './ports.json'

// Set to true once film_v001 holds every picture. Until then the page draws the live 3D world.
export const FILM_READY = true

export const fps = 15
export const TOTAL = Math.round(story.dur * fps)
export const SIZE = { width: 1280, height: 720 }
const BASE = `${import.meta.env.BASE_URL}cinematic/LCG07/_group/film_v001/`

// The pictures of the desk have a dark main monitor, for the live products' carousel
// (MainScreen.jsx), and end on the webcam with which LCG08 begins (PHASE00/scripts/webcam_tail.py).
const onDesk = (i) => i < 84 || i >= 1206
const DESK = `${import.meta.env.BASE_URL}cinematic/LCG07/_group/desk_v001/`

// The new film (owner, 2026-12-27): the world inside is the monitor's own parts, no city. A draft with
// every second picture, desk included (production: Film/Scripts/monitor_film_v002.py and v003). false = the city film.
export const INSIDE_MONITOR = true
export const STEP = INSIDE_MONITOR ? 2 : 1
const DRAFT = `${import.meta.env.BASE_URL}cinematic/LCG07/_group/monitor_draft_v004/`

// The way into the monitor is one slow zoom (Film/Scripts/monitor_zoom.py): from ZOOM.from on the desk is seen
// as it was at an earlier second, and at ZOOM.to the camera is inside.
const ZOOM = { from: 2.7, to: 5, end: 3.6367, slope: 0.0428 }
export function deskTime(T) {
  if (!INSIDE_MONITOR || T <= ZOOM.from || T > ZOOM.to + 1) return T
  const h = ZOOM.to - ZOOM.from
  const s = clamp((T - ZOOM.from) / h)
  return (2 * s ** 3 - 3 * s * s + 1) * ZOOM.from + (s ** 3 - 2 * s * s + s) * h + (3 * s * s - 2 * s ** 3) * ZOOM.end + (s ** 3 - s * s) * h * ZOOM.slope
}

export const frameUrl = (i) => (INSIDE_MONITOR
  ? `${DRAFT}f_${String(i - (i % STEP)).padStart(5, '0')}.webp`
  : `${onDesk(i) ? DESK : BASE}f_${String(i).padStart(5, '0')}.webp`)
export const stillOf = (T) => frameUrl(Math.min(TOTAL - 1, Math.round(T * fps)))

// Monitor, pixels, world, table, monitor again. The way inside the monitor has no cuts.
const cuts = INSIDE_MONITOR ? [CUT.table, CUT.desk] : Object.values(CUT)
const shots = Array.from({ length: TOTAL }, (_, i) => cuts.filter((t) => warp(i / fps) >= t).length)
export const sameShot = (a, b) => shots[a] === shots[b]

// Phones show a part of the picture above the text: [story time, middle of that part, its share of the width].
// At the credentials it follows the object that lights up (story.ht).
const PHONE = [[0, 0.5, 0.5], [2, 0.6, 0.5], [4.5, 0.5, 0.6], [20, 0.55, 0.6], [27, 0.55, 0.62], [31, 0.4, 0.62], [36, 0.3, 0.7], [41, 0.5, 0.7], [44, 0.26, 0.5], [45.1, 0.26, 0.5], [45.9, 0.405, 0.5], [47, 0.405, 0.5], [47.8, 0.595, 0.5], [48.9, 0.595, 0.5], [49.7, 0.74, 0.5], [51.5, 0.74, 0.5], [53.4, 0.5, 0.9], [56, 0.55, 0.65], [79, 0.5, 0.65], [84, 0.45, 0.6], [88, 0.66, 0.68]]
export function phonePart(T) {
  const i = clamp(PHONE.findLastIndex(([t]) => T >= t), 0, PHONE.length - 2)
  const [a, b] = [PHONE[i], PHONE[i + 1]]
  const k = ss(a[0], b[0], T)
  return { middle: mix(a[1], b[1], k), share: mix(a[2], b[2], k) }
}

// Where the picture stands on wide and on upright screens.
// Also used by the click on the desk (phase00/DeskZoom.jsx), which ends on this film.
// At the end both stand where LCG08 has its first picture.
export const wide = (box, i = 0) => fitRect(box.width, box.height, SIZE.width, SIZE.height, { fit: 'cover', focal: { x: mix(0.5, 0.9, ss(85, 88, i / fps)), y: 0.5 } })
export const upright = (box, i) => {
  const { middle, share } = phonePart(i / fps)
  const width = box.width / share
  const height = (width * SIZE.height) / SIZE.width
  return { x: Math.min(0, Math.max(box.width - width, box.width / 2 - width * middle)), y: Math.max(0, box.height * mix(0.32, 0.3, ss(85, 88, i / fps)) - height / 2), width, height }
}

// Where the four ports stand in the picture at story time T (credentials 0 to 3, left to right).
export function portInPicture(T, n) {
  const i = Math.floor(T * fps)
  const a = ports[i]
  if (!a) return null
  const b = ports[i + 1] ?? a
  const k = T * fps - i
  return { x: mix(a[2 * n], b[2 * n], k), y: mix(a[2 * n + 1], b[2 * n + 1], k) }
}

// A point of the world in the picture, as shares of its width and height.
export function pointInPicture(t, point) {
  const [x, y, z, lx, ly, lz, fov] = (t < CUT.table ? cameraB : cameraC)(t)
  const norm = (v) => v.map((c) => c / Math.hypot(...v))
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
  const ahead = norm([lx - x, ly - y, lz - z])
  const right = norm(cross(ahead, [0, 1, 0]))
  const up = cross(right, ahead)
  const v = [point[0] - x, point[1] - y, point[2] - z]
  const reach = dot(v, ahead) * Math.tan((fov * Math.PI) / 360)
  return { x: 0.5 + (dot(v, right) / reach / (SIZE.width / SIZE.height)) / 2, y: 0.5 - dot(v, up) / reach / 2 }
}
