// LCG06 · the draft pictures of the film, rendered in Blender (production: LCG06
// _Group/03_Assembly/Film/Draft/v005), and the clients on their panels.
// map.json comes from world06.py and pack08.py; it is never edited by hand.
import { fitRect } from '../../../core/responsive/ViewportManager'
import { clamp, mix, ss, story } from './clock'
import map from './map.json'

const BASE = `${import.meta.env.BASE_URL}cinematic/LCG06/`
export const { fps } = story
// The way in, the desk router that opens, has pictures of its own (PHASE00/scripts/router_open_pack.py):
// 30 a second, because the camera moves fast. The film follows with its `fps`.
const WAY = { seconds: story.scenes['LCG06-ENTER'][1], fps: 30 }
const WAY_IN = Math.round(WAY.seconds * WAY.fps)
const WAY_STORY = Math.round(WAY.seconds * fps) // the same in map.json and shots.json, which have `fps` everywhere
export const TOTAL = WAY_IN + Math.round(story.dur * fps) - WAY_STORY
export const pictureAt = (T) => (T < WAY.seconds ? T * WAY.fps : WAY_IN + (T - WAY.seconds) * fps)
export const storyIndex = (i) => (i < WAY_IN ? Math.floor((i * fps) / WAY.fps) : i - WAY_IN + WAY_STORY)
export const SIZE = { width: 1280, height: 720 }
const file = (i) => `f_${String(i).padStart(5, '0')}.webp`
export const frameUrl = (i) => (i < WAY_IN ? `${BASE}_group/enter_v002/${file(i)}` : `${BASE}_group/draft_v005/${file(i - WAY_IN)}`)
export const stillOf = (stop) => frameUrl(Math.round(pictureAt(story.stops[stop])))
export const logoUrl = (file) => `${BASE}P06-C04/v001/logos/${encodeURIComponent(file)}`

export const { tiles } = map
export const SECTORS = ['Government', 'Healthcare', 'Financial Services', 'Enterprise']
// The name visitors read; the short names are only keys in the film's files.
export const labelOf = (sector) => (sector === 'Enterprise' ? 'Enterprise Technology' : sector)
export const COLORS = { Government: '#78aaff', Healthcare: '#5ae8be', 'Financial Services': '#ffb260', Enterprise: '#be96ff' }
export const clientsOf = (sector) => tiles.filter((t) => t.sector === sector).sort((a, b) => a.i - b.i)

// Middle of the subject in every picture: right of the text, or central when the
// whole landscape is shown. wideAt: 1 when the whole picture is needed.
export const focusAt = (T) => map.focus[clamp(Math.round(T * fps), 0, map.focus.length - 1)]
export const wideAt = (T) => 1 - clamp((focusAt(T) - 0.5) / 0.13)

// Also used by the click on the desk (phase00/DeskZoom.jsx), which ends on this film.
// Wide screens: the whole picture; what does not fit is cut on the side of the
// text. Upright ones: the part with the clients, above the text, and in the
// middle while the three figures stand on the picture without text below.
const { Figures } = story.stops
const alone = (T) => ss(Figures - 0.9, Figures - 0.3, T) * (1 - ss(Figures + 0.3, Figures + 0.9, T))
export const placeOf = (box, phone, T) => {
  const focus = focusAt(T)
  if (!phone) return fitRect(box.width, box.height, SIZE.width, SIZE.height, { fit: 'cover', focal: { x: 0.5 + (focus - 0.5) * 2.6, y: 0.5 } })
  const width = box.width / mix(0.66, 1, wideAt(T))
  const height = (width * SIZE.height) / SIZE.width
  return { x: box.width / 2 - width * focus, y: Math.max(0, box.height * mix(0.27, 0.47, alone(T)) - height / 2), width, height }
}
