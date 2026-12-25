// LCG03 + LCG04 · the pictures of the film: where they are, and where one shot cuts to the next.
import story from './story.json'

export const fps = 24
const BASE = `${import.meta.env.BASE_URL}cinematic/LCG03/_group/film_v002/`
export const frameUrl = (i) => `${BASE}f_${String(i).padStart(5, '0')}.webp`

// 01 flows on from PC-EXIT, the desk shot runs on to `spark` (inside the DGX Spark), and the last shot runs into the way out.
export const CUTS = [...Object.entries(story.shots).filter(([id]) => !['01', '06', 'OUT'].includes(id)).map(([, { from }]) => from), story.spark].sort((a, b) => a - b)
const shotOf = (i) => CUTS.findLastIndex((T) => i >= T * fps - 1e-6)
export const sameShot = (a, b) => shotOf(a) === shotOf(b)

// A picture that shows what a shot is about, for pages without motion.
export const stillOf = (shot) => {
  const { from, to } = story.shots[shot]
  return frameUrl(Math.round((from + (to - from) * 0.78) * fps))
}
