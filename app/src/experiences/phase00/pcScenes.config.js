// PHASE00 · The two scenes round the story inside the PC: the overview after
// the camera went in, and the way back out to the desk.
const shared = { componentId: null, lcgId: null, status: 'ACTIVE', productionPath: '06_Master_Workstation', fit: 'cover', focal: { x: 0.8, y: 0.5 } }

export const overviewConfig = { ...shared, sceneId: 'PC-OVERVIEW', name: 'PC overview', anchorId: 'PC-OVERVIEW', publicDir: 'phase00/pc-overview' }
export const exitConfig = { ...shared, sceneId: 'PC-EXIT', name: 'Leaving the PC', anchorId: 'PC-EXIT', publicDir: 'phase00/pc-exit' }

// The phone pictures have the hardware in the middle.
export const forPhone = (config) => ({ ...config, focal: { x: 0.5, y: 0.5 } })

export const pinned = { pin: true, scrub: true } // the distance is in the manifest
export const still = { distance: 0, pin: false, scrub: true }

// The story, in page order. 'part' is the hardware that stands for it, 'seconds'
// the length of its pictures at their own speed (30 a second).
export const CHAPTERS = [
  { scene: 'P01-C01', seconds: 5, label: 'Identity', part: 'pump' },
  { scene: 'P02-C01', seconds: 5, label: 'About MindPROS', part: 'pump' },
  { scene: 'P02-C02', seconds: 7, label: 'Operating Philosophy', part: 'pump' },
  { scene: 'P01-C02', seconds: 8, label: 'Connected Delivery', part: 'board' },
  { scene: 'P03-C03', seconds: 8, label: 'Engagement Model', part: 'memory' },
  { scene: 'P01-C06', seconds: 8, label: 'Engagement Process', part: 'tube' },
  { scene: 'P06-C05', seconds: 8, label: 'Delivery Capabilities', part: 'card' },
  { scene: 'P06-C06', seconds: 8, label: 'Working Relationship', part: 'power' },
]

// One name for each part: the pump stands for three chapters.
export const topicOf = (part) => {
  const own = CHAPTERS.filter((chapter) => chapter.part === part)
  return own.length > 1 ? 'Who we are' : own[0].label
}

// Where each part is in the overview picture (0..1), computer and phone.
export const PARTS = [
  { id: 'pump', name: 'Pump', desktop: [0.483, 0.38], mobile: [0.427, 0.338] },
  { id: 'board', name: 'Motherboard', desktop: [0.702, 0.197], mobile: [0.64, 0.28] },
  { id: 'memory', name: 'Memory', desktop: [0.62, 0.26], mobile: [0.551, 0.33] },
  { id: 'tube', name: 'Cooling tube', desktop: [0.49, 0.139], mobile: [0.473, 0.231] },
  { id: 'card', name: 'Graphics card', desktop: [0.66, 0.78], mobile: [0.66, 0.522] },
  { id: 'power', name: 'Power lead', desktop: [0.575, 0.648], mobile: [0.575, 0.452] },
]
