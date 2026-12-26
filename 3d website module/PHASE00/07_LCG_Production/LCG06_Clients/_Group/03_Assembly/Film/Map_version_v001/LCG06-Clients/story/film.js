// LCG06 · the draft pictures of the film, rendered in Blender (production: LCG06
// _Group/03_Assembly/Film/Draft/v001), and where things stand in them. map.json
// comes from film06.py and pack06.py; it is never edited by hand.
import { mix, ss, story } from './clock'
import map from './map.json'

const BASE = `${import.meta.env.BASE_URL}cinematic/LCG06/`
export const { fps } = story
export const TOTAL = Math.round(story.dur * fps)
export const SIZE = { width: 1280, height: 720 }
export const frameUrl = (i) => `${BASE}_group/draft_v001/f_${String(i).padStart(5, '0')}.webp`
export const stillOf = (stop) => frameUrl(Math.round(story.stops[stop] * fps))
export const logoUrl = (file) => `${BASE}P06-C04/v001/logos/${encodeURIComponent(file)}`

export const { signs, tiles } = map
export const SECTORS = ['Government', 'Healthcare', 'Financial Services', 'Enterprise']
export const COLORS = { Government: '#78aaff', Healthcare: '#5ae8be', 'Financial Services': '#ffb260', Enterprise: '#be96ff' }
export const clientsOf = (sector) => tiles.filter((t) => t.sector === sector).sort((a, b) => a.i - b.i)

// Camera between two pictures: twelve numbers that turn a place on the board (mm)
// into [U, V, W]; U / W and V / W are shares of the picture's width and height.
export function cameraAt(T) {
  const at = Math.min(TOTAL - 1, Math.max(0, T * fps))
  const a = map.cams[Math.floor(at)]
  const b = map.cams[Math.min(TOTAL - 1, Math.floor(at) + 1)]
  return a.map((v, i) => mix(v, b[i], at % 1))
}

// Middle of the subject in the picture: right of the text, left of it, or central.
export function focusAt(T) {
  const { stops } = story
  return 0.65 - 0.3 * ss(stops.Healthcare, stops['Financial Services'], T) + 0.15 * ss(stops.Enterprise, stops.All, T)
}
export const wideAt = (T) => ss(story.stops.Enterprise, story.stops.All, T)
