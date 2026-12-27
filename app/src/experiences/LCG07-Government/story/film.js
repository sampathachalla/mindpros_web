// LCG07 · the pictures of the film: 15 per story second, rendered in Blender
// (production: LCG07 _Group/03_Assembly/Film). Where they are, where the film
// cuts, and where a point of the world stands in a picture.
import { fitRect } from '../../../core/responsive/ViewportManager'
import { cameraC, cameraB, clamp, CUT, mix, ss, story, warp } from './clock'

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

export const frameUrl = (i) => `${onDesk(i) ? DESK : BASE}f_${String(i).padStart(5, '0')}.webp`
export const stillOf = (T) => frameUrl(Math.min(TOTAL - 1, Math.round(T * fps)))

// Monitor, pixels, world, table, monitor again.
const cuts = Object.values(CUT)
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
