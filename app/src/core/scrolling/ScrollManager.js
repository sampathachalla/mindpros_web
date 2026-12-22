// Per-scene scroll progress (0..1) kept outside React state. Players read it
// on the shared frame loop; nothing re-renders on scroll.
const scenes = new Map()

function entry(sceneId) {
  let e = scenes.get(sceneId)
  if (!e) {
    e = { progress: 0, direction: 1, active: false, listeners: new Set() }
    scenes.set(sceneId, e)
  }
  return e
}

export function clamp01(v) {
  return Number.isFinite(v) ? Math.min(1, Math.max(0, v)) : 0
}

export function setProgress(sceneId, progress, direction) {
  const e = entry(sceneId)
  const p = clamp01(progress)
  e.direction = direction ?? (p >= e.progress ? 1 : -1)
  e.progress = p
  for (const fn of e.listeners) fn(p, e.direction)
}

export function setActive(sceneId, active) {
  entry(sceneId).active = active
}

export function getScrollState(sceneId) {
  const e = entry(sceneId)
  return { progress: e.progress, direction: e.direction, active: e.active }
}

export function onProgress(sceneId, fn) {
  const e = entry(sceneId)
  e.listeners.add(fn)
  return () => e.listeners.delete(fn)
}

export function resetScene(sceneId) {
  const e = scenes.get(sceneId)
  if (e) {
    e.progress = 0
    e.direction = 1
    for (const fn of e.listeners) fn(0, 1)
  }
}
