// Mutable runtime measurements written by the players and read by the dev
// panel on a slow interval. Plain object writes only: no React state, no cost
// when the panel is closed. Every value here is measured, never estimated,
// except `decodedBytes`, which is width x height x 4 per decoded frame.
const scenes = new Map()

export function sceneStats(sceneId) {
  let s = scenes.get(sceneId)
  if (!s) {
    s = { sceneId, renderer: null, frame: null, totalFrames: null, progress: 0, mediaWidth: null, mediaHeight: null,
      canvasWidth: null, canvasHeight: null, lastDrawMs: null, avgDrawMs: null, draws: 0, loadedAssets: 0,
      decodedBytes: 0, errors: [], camera: null, assetVersion: null, groupId: null, componentId: null, updated: 0 }
    scenes.set(sceneId, s)
  }
  return s
}

export function recordDraw(sceneId, ms) {
  const s = sceneStats(sceneId)
  s.lastDrawMs = ms
  s.draws += 1
  s.avgDrawMs = s.avgDrawMs == null ? ms : s.avgDrawMs * 0.9 + ms * 0.1
  s.updated = performance.now()
}

export function recordError(sceneId, message) {
  const s = sceneStats(sceneId)
  s.errors = [...s.errors.slice(-4), message]
}

export function clearScene(sceneId) {
  scenes.delete(sceneId)
}

export function allSceneStats() {
  return [...scenes.values()]
}
