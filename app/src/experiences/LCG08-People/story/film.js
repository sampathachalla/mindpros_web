// LCG08 · the draft pictures of the film: 15 per story second, rendered in
// Blender (production: LCG08 _Group/03_Assembly/Film/Draft/v002).
export const fps = 15
export const TOTAL = 285
export const SIZE = { width: 1280, height: 720 }
const BASE = `${import.meta.env.BASE_URL}cinematic/LCG08/_group/draft_v002/`

export const frameUrl = (i) => `${BASE}f_${String(i).padStart(5, '0')}.webp`
export const stillOf = (T) => frameUrl(Math.min(TOTAL - 1, Math.round(T * fps)))
