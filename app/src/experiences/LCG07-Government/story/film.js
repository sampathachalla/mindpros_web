// LCG07 · the pictures of the film: 15 per story second, rendered in Blender
// (production: LCG07 _Group/03_Assembly/Film). Where they are, where the film
// cuts, and where a point of the world stands in a picture.
import { cameraC, cameraB, clamp, CUT, mix, ss, story, warp } from './clock'

// Set to true once film_v001 holds every picture. Until then the page draws the live 3D world.
export const FILM_READY = false

export const fps = 15
export const TOTAL = Math.round(story.dur * fps)
export const SIZE = { width: 1280, height: 720 }
const BASE = `${import.meta.env.BASE_URL}cinematic/LCG07/_group/film_v001/`

export const frameUrl = (i) => `${BASE}f_${String(i).padStart(5, '0')}.webp`
export const stillOf = (T) => frameUrl(Math.min(TOTAL - 1, Math.round(T * fps)))

// Monitor, pixels, world, table, monitor again.
const cuts = Object.values(CUT)
const shots = Array.from({ length: TOTAL }, (_, i) => cuts.filter((t) => warp(i / fps) >= t).length)
export const sameShot = (a, b) => shots[a] === shots[b]

// Phones show a part of the picture above the text: [story time, middle of that part, its share of the width].
const PHONE = [[0, 0.5, 0.5], [2, 0.6, 0.5], [4.5, 0.5, 0.6], [20, 0.55, 0.6], [27, 0.55, 0.62], [31, 0.4, 0.62], [36, 0.3, 0.7], [41, 0.5, 0.7], [43, 0.5, 1], [53, 0.5, 1], [56, 0.55, 0.65], [79, 0.5, 0.65], [84, 0.45, 0.6], [88, 0.5, 0.55]]
export function phonePart(T) {
  const i = clamp(PHONE.findLastIndex(([t]) => T >= t), 0, PHONE.length - 2)
  const [a, b] = [PHONE[i], PHONE[i + 1]]
  const k = ss(a[0], b[0], T)
  return { middle: mix(a[1], b[1], k), share: mix(a[2], b[2], k) }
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
