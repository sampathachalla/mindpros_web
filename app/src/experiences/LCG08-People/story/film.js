// LCG08 · the draft pictures of the film: 15 per story second, rendered in
// Blender (production: LCG08 _Group/03_Assembly/Film/Draft/v002).
import { fitRect } from '../../../core/responsive/ViewportManager'
import { mix, ss } from './clock'

export const fps = 15
export const TOTAL = 285
export const SIZE = { width: 1280, height: 720 }
const BASE = `${import.meta.env.BASE_URL}cinematic/LCG08/_group/draft_v002/`

// In the first pictures the monitor under the webcam is dark (PHASE00/scripts/webcam_tail.py).
const START = `${import.meta.env.BASE_URL}cinematic/LCG08/_group/start_v001/`

export const frameUrl = (i) => `${i < 18 ? START : BASE}f_${String(i).padStart(5, '0')}.webp`
export const stillOf = (T) => frameUrl(Math.min(TOTAL - 1, Math.round(T * fps)))

// Also used by the click on the desk (phase00/DeskZoom.jsx), which ends on this film.
// Wide screens: the whole picture; what does not fit is cut on the free left
// side, and on both sides in the overview. Upright ones: the picture above the text, and in
// the middle once the text is gone.
export const placeOf = (box, phone, T) => {
  const overview = ss(15, 17, T)
  if (!phone) return fitRect(box.width, box.height, SIZE.width, SIZE.height, { fit: 'cover', focal: { x: mix(0.9, 0.5, overview), y: 0.5 } })
  const width = box.width / mix(0.68, 1, overview)
  const height = (width * SIZE.height) / SIZE.width
  return { x: box.width - width, y: Math.max(0, box.height * mix(0.3, 0.47, ss(15.8, 17, T)) - height / 2), width, height }
}
