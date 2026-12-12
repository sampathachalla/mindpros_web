export const SCENE_COUNT = 6
export const STORY_COUNT = 5

export const PILLARS = [
  { id: 'talent', name: 'Talent', domain: 'People', scene: 1, story: 0 },
  { id: 'build', name: 'Build', domain: 'Products', scene: 2, story: 1 },
  { id: 'operate', name: 'Operate', domain: 'Platforms', scene: 3, story: 2 },
  { id: 'govern', name: 'Govern', domain: 'Programs', scene: 4, story: 3 },
]

export const HERO_SCENES = [
  {
    id: 'intro',
    index: 0,
    kicker: 'MindPROS',
    title: 'Technology that earns its place.',
    body: 'One accountable partner connecting people, products, platforms, and programs.',
  },
  {
    id: 'talent',
    index: 1,
    kicker: 'Talent',
    title: 'People',
    body: 'Technical talent, staff augmentation, and specialized delivery teams.',
  },
  {
    id: 'build',
    index: 2,
    kicker: 'Build',
    title: 'Products',
    body: 'Product engineering, software development, automation, and AI-enabled systems.',
  },
  {
    id: 'operate',
    index: 3,
    kicker: 'Operate',
    title: 'Platforms',
    body: 'Data-center operations, infrastructure, connectivity, monitoring, and operational support.',
  },
  {
    id: 'govern',
    index: 4,
    kicker: 'Govern',
    title: 'Programs',
    body: 'Project leadership, program management, government contract delivery, and delivery coordination.',
  },
  {
    id: 'connected',
    index: 5,
    kicker: 'Connected delivery',
    title: 'Four disciplines. One accountable partner.',
    body: 'Talent, Build, Operate, and Govern stay connected, so nothing gets lost between handoffs.',
    accent: ['One', 'accountable', 'partner.'],
  },
]

export const STORY_SCENES = [
  HERO_SCENES[1],
  HERO_SCENES[2],
  HERO_SCENES[3],
  HERO_SCENES[4],
  HERO_SCENES[5],
]

const REST_POSITIONS = {
  talent: { x: 20, y: 24 },
  build: { x: 80, y: 24 },
  operate: { x: 20, y: 76 },
  govern: { x: 80, y: 76 },
}

const FOCUS_POSITIONS = {
  talent: { x: 32, y: 36 },
  build: { x: 68, y: 36 },
  operate: { x: 32, y: 66 },
  govern: { x: 68, y: 66 },
}

export function getSpokePath(x, y, coreX = 50, coreY = 50) {
  const outward = x < coreX ? -1 : 1
  const downward = y > coreY ? 1 : -1
  const startX = coreX + outward * 7.5
  const startY = coreY + downward * 3.2
  const elbowX = coreX + (x - coreX) * 0.52
  const elbowY = coreY + downward * 11
  const joinX = x - outward * 1.5
  const joinY = y - downward * 8.5

  return `M ${startX} ${startY} L ${elbowX} ${elbowY} L ${joinX} ${elbowY} L ${joinX} ${joinY}`
}

export function getHubLayout(sceneIndex) {
  const focusedId = PILLARS.find((pillar) => pillar.scene === sceneIndex)?.id ?? null
  const connected = sceneIndex === SCENE_COUNT - 1
  const intro = sceneIndex === 0

  return PILLARS.map((pillar) => {
    const focused = pillar.id === focusedId
    const position = focused ? FOCUS_POSITIONS[pillar.id] : REST_POSITIONS[pillar.id]
    const dimmed = Boolean(focusedId) && !focused
    const lit = intro || connected || focused

    return {
      ...pillar,
      ...position,
      focused,
      dimmed,
      lit,
      path: getSpokePath(position.x, position.y),
    }
  })
}

export function sceneFromProgress(progress, count = SCENE_COUNT) {
  if (progress <= 0) return 0
  if (progress >= 1) return count - 1
  return Math.min(count - 1, Math.floor(progress * count))
}

export function progressForScene(sceneIndex, count = SCENE_COUNT) {
  const clamped = Math.max(0, Math.min(count - 1, sceneIndex))
  return (clamped + 0.42) / count
}
