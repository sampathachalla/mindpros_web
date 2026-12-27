// LCG03 · the six white keys of the Codex Micro, which carry the capabilities, and the overviews.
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

// The overviews, between story times. The six capabilities are a list in the text column
// (`next` is the one the camera goes into); the others are buttons that stand on their part
// of the picture (places: anchors.json, in the order of these lists).
const list = (...items) => items.map(([shot, name]) => ({ shot, name }))
export const CHOICES = [
  { when: HOPS.map(({ from, into }) => ({ from: from + 1.3, to: from + 3.7, next: into })), items: KEYS },
  { when: [{ from: shots['03'].from + 7.2, to: shots['03'].from + 9.6 }], items: list(['04A', 'Specialized consultants'], ['04B', 'Project delivery pods'], ['04C', 'Scaled workforce support']) },
  { when: [{ from: shots['06'].from + 7.6, to: shots['06'].from + 9.8 }], items: list(['07A', 'Start AI with a workflow'], ['07B', 'Staffing and delivery clarity'], ['07C', 'Data-center documentation'], ['07D', 'Government before award']) },
  { when: [{ from: shots['08'].from + 7.8, to: shots['08'].from + 9.8 }], items: list(['09A', 'Enterprise assistants'], ['09B', 'Service automation'], ['09C', 'Document intelligence']) },
]
