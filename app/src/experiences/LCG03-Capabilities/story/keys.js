// LCG03 · the six white keys of the Codex Micro, which carry the capabilities, and their overviews.
import story from './story.json'

const { shots } = story
export const KEYS = [
  { shot: '02A', name: 'IT staff augmentation' },
  { shot: '02B', name: 'Product development' },
  { shot: '02C', name: 'AI bots and enabled systems' },
  { shot: '02D', name: 'Project and program management' },
  { shot: '02E', name: 'Data-center management' },
  { shot: '02F', name: 'State and federal government contract management' },
]

// Between two capabilities the camera comes out of key `out`, sees the whole pad, and goes into key `into`.
export const HOPS = KEYS.map((_, i) => ({ ...shots[`H${i + 1}`], out: i, into: (i + 1) % KEYS.length }))
export const HOLD = 3 // seconds into a hop: the whole pad, just before the camera goes in

// The overviews, between story times: the six capabilities are a list in the text column
// (`next` is the one the camera goes into).
export const OVERVIEWS = HOPS.map(({ from, into }) => ({ from: from + 1.3, to: from + 3.7, next: into }))
