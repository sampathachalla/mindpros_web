// LCG06 · the draft pictures of the film, rendered in Blender (production: LCG06
// _Group/03_Assembly/Film/Draft/v002_spiral), and the clients on their tiles.
// map.json comes from film06_spiral.py and pack06.py; it is never edited by hand.
import { ss, story } from './clock'
import map from './map.json'

const BASE = `${import.meta.env.BASE_URL}cinematic/LCG06/`
export const { fps } = story
export const TOTAL = Math.round(story.dur * fps)
export const SIZE = { width: 1280, height: 720 }
export const frameUrl = (i) => `${BASE}_group/draft_v002/f_${String(i).padStart(5, '0')}.webp`
export const stillOf = (stop) => frameUrl(Math.round(story.stops[stop] * fps))
export const logoUrl = (file) => `${BASE}P06-C04/v001/logos/${encodeURIComponent(file)}`

export const { tiles } = map
export const SECTORS = ['Government', 'Healthcare', 'Financial Services', 'Enterprise']
export const COLORS = { Government: '#78aaff', Healthcare: '#5ae8be', 'Financial Services': '#ffb260', Enterprise: '#be96ff' }
export const clientsOf = (sector) => tiles.filter((t) => t.sector === sector).sort((a, b) => a.i - b.i)

// Middle of the subject in the picture: right of the text, at the end central.
export const focusAt = (T) => 0.65 - 0.15 * wideAt(T)
export const wideAt = (T) => ss(story.signal.All, story.stops.All, T)
