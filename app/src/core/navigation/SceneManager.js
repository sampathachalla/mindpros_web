// Resolves scene ids (PHASE00, LCG03, P03-C02, S01) against the generated
// registry, tracks the active scene and releases a group's media when the
// visitor moves to another group.
import { COMPONENTS, LCGS, PHASE00, PATHWAYS, SEQUENTIAL_TRANSITIONS } from '../../config/registry.generated'
import { forgetManifest, loadManifest } from '../../services/manifestService'

// Scenes around the desk that are not one of the 42 components.
const DESK_SCENES = { 'PC-OVERVIEW': 'phase00/pc-overview', 'PC-EXIT': 'phase00/pc-exit' }

const releasers = new Map() // sceneId -> Set<fn>
let activeScene = null
let activeGroup = null
const listeners = new Set()

export function getComponent(componentId) {
  return COMPONENTS.find((c) => c.id === componentId) ?? null
}

export function getGroup(lcgId) {
  return LCGS.find((g) => g.id === lcgId) ?? null
}

export function getPathway(id) {
  return PATHWAYS.find((p) => p.id === id) ?? null
}

// The public/cinematic folder for any scene id.
export function publicDirFor(sceneId) {
  if (sceneId === PHASE00.id) return PHASE00.publicDir
  if (DESK_SCENES[sceneId]) return DESK_SCENES[sceneId]
  const component = getComponent(sceneId)
  if (component) return component.publicDir
  const pathway = getPathway(sceneId)
  if (pathway) return pathway.publicDir
  const sequential = SEQUENTIAL_TRANSITIONS.find((t) => t.id === sceneId)
  if (sequential) return sequential.publicDir
  return null
}

export function loadSceneManifest(sceneId, options) {
  const dir = publicDirFor(sceneId)
  if (!dir) return Promise.reject(new Error(`Unknown scene ${sceneId}`))
  return loadManifest(dir, options)
}

// Players register a release callback so their caches can be dropped when
// the visitor leaves the group.
export function registerRelease(sceneId, fn) {
  let set = releasers.get(sceneId)
  if (!set) {
    set = new Set()
    releasers.set(sceneId, set)
  }
  set.add(fn)
  return () => set.delete(fn)
}

export function releaseScene(sceneId) {
  releasers.get(sceneId)?.forEach((fn) => fn())
}

export function setActiveScene(sceneId) {
  if (sceneId === activeScene) return
  const component = getComponent(sceneId)
  const nextGroup = component?.lcgId ?? (sceneId === PHASE00.id ? PHASE00.id : activeGroup)
  if (activeGroup && nextGroup !== activeGroup) {
    const leaving = activeGroup === PHASE00.id ? [PHASE00.id] : COMPONENTS.filter((c) => c.lcgId === activeGroup).map((c) => c.id)
    leaving.forEach(releaseScene)
  }
  activeScene = sceneId
  activeGroup = nextGroup
  listeners.forEach((fn) => fn(activeScene, activeGroup))
}

export function getActiveScene() {
  return { sceneId: activeScene, groupId: activeGroup }
}

export function onActiveSceneChange(fn) {
  listeners.add(fn)
  return () => listeners.delete(fn)
}

export function reloadManifests(sceneId) {
  forgetManifest(sceneId ? publicDirFor(sceneId) : undefined)
}

// Only scenes whose delivery assets exist may be shown to visitors.
export function isPublishable(manifest) {
  return !!manifest && manifest.status === 'ACTIVE' && !!(manifest.desktop || manifest.mobile)
}
