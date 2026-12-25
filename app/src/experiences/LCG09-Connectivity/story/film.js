// LCG09 · the pictures of the film: 15 per story second, rendered in Blender
// (production: LCG09 _Group/03_Assembly/Film). Beside the film there are short
// ways straight to F2, F3 and F4, the five answers of the message press, and the
// way out for a visitor who leaves the form as it is.
export const fps = 15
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
export const stillOf = (T) => frameUrl(Math.round(T * fps))
