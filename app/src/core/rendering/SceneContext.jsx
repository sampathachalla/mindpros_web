// Per-scene shared state: configuration, loaded manifest and anchors, the
// stage element (so overlays and interaction buttons can render inside the
// pinned stage) and the current media layout rect (updated on resize only).
import { createContext, useContext, useEffect, useMemo, useState } from 'react'
import { useSceneManifest } from '../../hooks/cinematic/useCinematic'
import { loadAnchors } from '../../services/manifestService'
import { useDevFlag } from '../../devtools/devState'

const SceneContext = createContext(null)

function sameRect(a, b) {
  return a && b && a.x === b.x && a.y === b.y && a.width === b.width && a.height === b.height
}

export function SceneProvider({ config, children }) {
  const reloadKey = useDevFlag('reloadKey')
  const { manifest, error, loading } = useSceneManifest(config.sceneId, reloadKey)
  const [anchors, setAnchors] = useState([])
  const [stageEl, setStageEl] = useState(null)
  const [layout, setLayoutState] = useState(null)

  useEffect(() => {
    if (!manifest) return undefined
    const controller = new AbortController()
    loadAnchors(manifest, { signal: controller.signal }).then(setAnchors).catch(() => setAnchors([]))
    return () => controller.abort()
  }, [manifest])

  const value = useMemo(() => ({
    config,
    manifest,
    error,
    loading,
    anchors,
    stageEl,
    setStageEl,
    layout,
    setLayout: (rect, box) => setLayoutState((prev) => (prev && sameRect(prev.rect, rect) ? prev : { rect, box })),
  }), [config, manifest, error, loading, anchors, stageEl, layout])

  return <SceneContext.Provider value={value}>{children}</SceneContext.Provider>
}

export function useScene() {
  const scene = useContext(SceneContext)
  if (!scene) throw new Error('useScene() must be used inside <SceneProvider>')
  return scene
}
