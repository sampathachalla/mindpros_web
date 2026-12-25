// LCG03 · the keys of the real Codex Micro, in units of 100 mm from its middle
// (x right, z towards the user). The six white ones carry the capabilities.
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

// The overviews: buttons that stand on their 3D part, between two story times.
const REGIONS = [['07A', -6, -4, 'Start AI with a workflow'], ['07B', 6, -4, 'Staffing and delivery clarity'], ['07C', 6, 4.5, 'Data-center documentation'], ['07D', -6, 4.5, 'Government before award']]
const BAYS = [['04A', -8, 'Specialized consultants'], ['04B', -6, 'Project delivery pods'], ['04C', -4, 'Scaled workforce support']]
const FACILITIES = [['09A', 8.9, 'Enterprise assistants'], ['09B', 10.3, 'Service automation'], ['09C', 11.7, 'Document intelligence']]
export const CHOICES = [
  { from: 6.6, to: 9.2, items: KEYS.map(({ x, z, shot, name }) => ({ shot, name, at: [x, CAP + 0.1, z] })) },
  { from: 68.2, to: 70.6, items: BAYS.map(([shot, x, name]) => ({ shot, name, at: [x, 0.2, -1.3] })) },
  { from: 147.6, to: 149.8, items: REGIONS.map(([shot, x, z, name]) => ({ shot, name, at: [x, 0.6, z + 0.4] })) },
  { from: 196.8, to: 198.8, items: FACILITIES.map(([shot, x, name], i) => ({ shot, name, at: [x, 0.2, -3.4 - i * 0.2] })) },
]
