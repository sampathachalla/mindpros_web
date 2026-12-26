// LCG06 · the draft pictures of the film, rendered in Blender (production: LCG06
// _Group/03_Assembly/Film/Draft/v005), and the clients on their panels.
// map.json comes from world06.py and pack08.py; it is never edited by hand.
import { clamp, story } from './clock'
import map from './map.json'

const BASE = `${import.meta.env.BASE_URL}cinematic/LCG06/`
export const { fps } = story
export const TOTAL = Math.round(story.dur * fps)
export const SIZE = { width: 1280, height: 720 }
// The dev server lists public/ only when it starts; by way of /public/ new pictures show without a restart.
const FRAMES = import.meta.env.DEV ? `${import.meta.env.BASE_URL}public/cinematic/LCG06/` : BASE
export const frameUrl = (i) => `${FRAMES}_group/draft_v005/f_${String(i).padStart(5, '0')}.webp`
export const stillOf = (stop) => frameUrl(Math.round(story.stops[stop] * fps))
export const logoUrl = (file) => `${BASE}P06-C04/v001/logos/${encodeURIComponent(file)}`

export const { tiles } = map
export const SECTORS = ['Government', 'Healthcare', 'Financial Services', 'Enterprise']
// The name visitors read; the short names are only keys in the film's files.
export const labelOf = (sector) => (sector === 'Enterprise' ? 'Enterprise Technology' : sector)
export const COLORS = { Government: '#78aaff', Healthcare: '#5ae8be', 'Financial Services': '#ffb260', Enterprise: '#be96ff' }
export const clientsOf = (sector) => tiles.filter((t) => t.sector === sector).sort((a, b) => a.i - b.i)

// Middle of the subject in every picture: right of the text, or central when the
// whole landscape is shown. wideAt: 1 when the whole picture is needed.
export const focusAt = (T) => map.focus[clamp(Math.round(T * fps), 0, TOTAL - 1)]
export const wideAt = (T) => 1 - clamp((focusAt(T) - 0.5) / 0.13)
