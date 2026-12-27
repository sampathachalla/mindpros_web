// LCG03 + LCG04 · the pictures of the film: where they are, and where one shot cuts to the next.
import { fitRect } from '../../../core/responsive/ViewportManager'
import story from './story.json'

export const fps = 24
export const SIZE = { width: 1280, height: 720 }
const BASE = `${import.meta.env.BASE_URL}cinematic/LCG03/_group/film_v002/`
export const frameUrl = (i) => `${BASE}f_${String(i).padStart(5, '0')}.webp`

// 01 flows on from PC-EXIT, the desk shot runs on to `spark` (inside the DGX Spark), and the last shot runs into the way out.
export const CUTS = [...Object.entries(story.shots).filter(([id]) => !['01', '06', 'OUT'].includes(id)).map(([, { from }]) => from), story.spark].sort((a, b) => a - b)
const shotOf = (i) => CUTS.findLastIndex((T) => i >= T * fps - 1e-6)
export const sameShot = (a, b) => shotOf(a) === shotOf(b)

// Also used by the click on the desk (phase00/DeskZoom.jsx), which ends on this film.
// Wide screens: the whole picture, the free side cut first. Upright ones: the right part of it, above the text.
export const placeOf = (box, phone) => {
  if (!phone) return fitRect(box.width, box.height, SIZE.width, SIZE.height, { fit: 'cover', focal: { x: 0.9, y: 0.5 } })
  const width = box.width / 0.68
  const height = (width * SIZE.height) / SIZE.width
  return { x: box.width - width, y: Math.max(0, box.height * 0.3 - height / 2), width, height }
}

// A picture that shows what a shot is about, for pages without motion.
export const stillOf = (shot) => {
  const { from, to } = story.shots[shot]
  return frameUrl(Math.round((from + (to - from) * 0.78) * fps))
}
