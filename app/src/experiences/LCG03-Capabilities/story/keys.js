// LCG03 · the keys of the real Codex Micro, in units of 100 mm from its middle
// (x right, z towards the user). The six white ones carry the capabilities.
import story from './story.json'

const { shots } = story
export const KEYS = [
  { sign: 'team', x: -0.324, z: 0.068, shot: '02A', name: 'IT staff augmentation' },
  { sign: 'laptop', x: -0.108, z: 0.068, shot: '02B', name: 'Product development' },
  { sign: 'robot', x: 0.108, z: 0.068, shot: '02C', name: 'AI bots and enabled systems' },
  { sign: 'links', x: 0.324, z: 0.068, shot: '02D', name: 'Project and program management' },
  { sign: 'servers', x: 0, z: 0.277, shot: '02E', name: 'Data-center management', wide: true },
  { sign: 'building', x: 0.324, z: 0.277, shot: '02F', name: 'State and federal government contract management' },
]
export const FROSTED = [[-0.108, -0.35], [0.108, -0.35], [-0.324, -0.141], [-0.108, -0.141], [0.108, -0.141], [0.324, -0.141]]
export const CAP = 0.27 // underside of the caps

// Between two capabilities the camera comes out of key `out`, sees the whole pad, and goes into key `into`.
export const HOPS = KEYS.map((_, i) => ({ ...shots[`H${i + 1}`], out: i, into: (i + 1) % KEYS.length }))
export const HOLD = 3 // seconds into a hop: the whole pad, just before the camera goes in

// The overviews: buttons that stand on their 3D part, between story times.
// `next` is the button the camera goes into in that window.
const REGIONS = [['07A', -6, -4, 'Start AI with a workflow'], ['07B', 6, -4, 'Staffing and delivery clarity'], ['07C', 6, 4.5, 'Data-center documentation'], ['07D', -6, 4.5, 'Government before award']]
const BAYS = [['04A', -8, 'Specialized consultants'], ['04B', -6, 'Project delivery pods'], ['04C', -4, 'Scaled workforce support']]
const FACILITIES = [['09A', 8.9, 'Enterprise assistants'], ['09B', 10.3, 'Service automation'], ['09C', 11.7, 'Document intelligence']]
export const CHOICES = [
  { when: [{ from: 6.6, to: 9.2, next: 0 }, ...HOPS.map(({ from, into }) => ({ from: from + 1.3, to: from + 3.7, next: into }))], items: KEYS.map(({ x, z, shot, name }) => ({ shot, name, at: [x, CAP + 0.1, z] })) },
  { when: [{ from: shots['03'].from + 7.2, to: shots['03'].from + 9.6 }], items: BAYS.map(([shot, x, name]) => ({ shot, name, at: [x, 0.2, -1.3] })) },
  { when: [{ from: shots['06'].from + 7.6, to: shots['06'].from + 9.8 }], items: REGIONS.map(([shot, x, z, name]) => ({ shot, name, at: [x, 0.6, z + 0.4] })) },
  { when: [{ from: shots['08'].from + 7.8, to: shots['08'].from + 9.8 }], items: FACILITIES.map(([shot, x, name], i) => ({ shot, name, at: [x, 0.2, -3.4 - i * 0.2] })) },
]
