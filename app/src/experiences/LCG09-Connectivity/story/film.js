// LCG09 · the pictures of the film: 15 per story second, rendered in Blender
// (production: LCG09 _Group/03_Assembly/Film). Beside the film there are short
// ways straight to F2, F3 and F4, the five answers of the message press, and the
// way out for a visitor who leaves the form as it is.
import { fitRect } from '../../../core/responsive/ViewportManager'
import { clamp, ss } from './clock'

export const fps = 15
const EYEBROW = 0.0815 // about the height of the opening's first line in the picture
export const SIZE = { width: 1280, height: 720 }
const BASE = `${import.meta.env.BASE_URL}cinematic/LCG09/_group/film_v001/`
const two = (i) => String(i).padStart(2, '0')

export const frameUrl = (i) => `${BASE}f_${String(i).padStart(5, '0')}.webp`
export const CLIP = 14 // pictures in one short way
export const clipUrl = (n, i) => `${BASE}clip_F${n}_${two(i)}.webp`
export const FIELD = 12 // pictures in one answer
export const fieldUrl = (name, i) => `${BASE}field_${name}_${two(i)}.webp`
export const SKIP = [885, 896] // these pictures have a second version without the envelope
export const skipUrl = (i) => `${BASE}skip_${two(i - SKIP[0])}.webp`
// The opening: the keyboard stands still while its text is read. The film has flying light
// between these two pictures (it once typed the text); the page leaves that out and melts
// from the dark keyboard to the one whose keys are lit.
export const OPENING = [39, 164]
export const openingLight = (T) => ss(4, 7, T)
// The map with all five offices: the film stops while the ring of the last one still runs
// out over the pins. These pictures let it finish there, with the camera standing still.
export const MAP = 22
export const RING = 10
export const ringUrl = (i) => `${BASE}ring_${two(i + 1)}.webp`

export const stillOf = (T) => (T === MAP ? ringUrl(RING - 1) : frameUrl(Math.round(T * fps)))

const INSIDE = [[11.4, 24.3], [25.6, 38.3], [39.5, 52.4], [53.5, 60.4]] // phones: closer than the whole keyboard

// Also used by the click on the desk (phase00/DeskZoom.jsx), which ends on this film.
// Wide screens: the whole picture. Upright ones: a part of it, above the text.
export const placeOf = (box, phone, T) => {
  if (!phone) {
    const rect = fitRect(box.width, box.height, SIZE.width, SIZE.height, { fit: 'cover', focal: { x: T > 54 && T < 60 ? 0 : 0.6, y: 0.6 } })
    // Low, wide windows cut the top off: the opening keeps its first line of text in view.
    const down = Math.max(0, Math.min(0, 16 - EYEBROW * rect.height) - rect.y) * (1 - ss(11, 12, T))
    return { ...rect, y: rect.y + down }
  }
  const near = Math.max(...INSIDE.map(([a, b]) => ss(a, a + 0.7, T) * (1 - ss(b - 0.4, b + 0.3, T))))
  const width = box.width * (1.2 + 0.55 * near)
  const height = (width * SIZE.height) / SIZE.width
  const focus = T > 53 && T < 61 ? 0.3 : T > 12 && T < 23.5 ? 0.52 : 0.7
  return { x: clamp(box.width / 2 - width * (0.5 + (focus - 0.5) * near), box.width - width, 0), y: Math.max(0, box.height * 0.27 - height / 2), width, height }
}
