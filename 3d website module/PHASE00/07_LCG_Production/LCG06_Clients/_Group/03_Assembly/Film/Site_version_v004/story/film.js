// LCG06 · the draft pictures of the film, rendered in Blender (production: LCG06
// _Group/03_Assembly/Film/Draft/v004), and the clients on their tiles.
// map.json comes from film07.py and pack07.py; it is never edited by hand.
import { ss, story } from './clock'
import map from './map.json'

const BASE = `${import.meta.env.BASE_URL}cinematic/LCG06/`
export const { fps } = story
export const TOTAL = Math.round(story.dur * fps)
export const SIZE = { width: 1280, height: 720 }
export const frameUrl = (i) => `${BASE}_group/draft_v004/f_${String(i).padStart(5, '0')}.webp`
// The still pictures lie beside the code: files added to public/ stay black until the dev server restarts.
const stills = import.meta.glob('./stills/*.webp', { eager: true, query: '?url', import: 'default' })
export const stillUrl = (i) => stills[`./stills/f_${String(i).padStart(5, '0')}.webp`]
export const stillOf = (stop) => stillUrl(Math.round(story.stops[stop] * fps))
export const logoUrl = (file) => `${BASE}P06-C04/v001/logos/${encodeURIComponent(file)}`

export const { tiles } = map
export const SECTORS = ['Government', 'Healthcare', 'Financial Services', 'Enterprise']
// The name visitors read; the short names are only keys in the film's files.
export const labelOf = (sector) => (sector === 'Enterprise' ? 'Enterprise Technology' : sector)
export const COLORS = { Government: '#78aaff', Healthcare: '#5ae8be', 'Financial Services': '#ffb260', Enterprise: '#be96ff' }
export const clientsOf = (sector) => tiles.filter((t) => t.sector === sector).sort((a, b) => a.i - b.i)

// The three company figures side by side need the whole picture, too.
export const figuresAt = (T) => ss(story.stops.Organizations, story.stops.Figures, T) * (1 - ss(story.stops.Figures, story.stops.Figures + 1.2, T))

// Middle of the subject in the picture: right of the text, at the end central.
export const focusAt = (T) => 0.65 - 0.15 * Math.max(wideAt(T), figuresAt(T))
export const wideAt = (T) => ss(story.signal.All, story.stops.All, T)
