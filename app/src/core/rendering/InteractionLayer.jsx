// Clickable device regions over the stage. A button exists only for a
// pathway whose transition and destination are both published; positions come
// from the scene's anchors.json (normalised render coordinates) projected with
// the same fit rect as the media. Dev builds can overlay every anchor.
import { useEffect, useState } from 'react'
import { createPortal } from 'react-dom'
import { useScene } from './SceneContext'
import { navigate, pathwayAvailability } from '../navigation/TransitionManager'
import { useNavigationHost } from '../navigation/NavigationHost'
import { projectAnchor } from '../responsive/ViewportManager'
import { useDevFlag } from '../../devtools/devState'
import AnchorOverlay from '../../devtools/AnchorOverlay'

export default function InteractionLayer({ pathwayIds = [] }) {
  const { config, anchors, stageEl, layout } = useScene()
  const host = useNavigationHost()
  const showAnchors = useDevFlag('showAnchors')
  const [available, setAvailable] = useState([])
  const key = pathwayIds.join(',')

  useEffect(() => {
    let live = true
    if (!key) return undefined
    Promise.all(key.split(',').map(pathwayAvailability)).then((results) => {
      if (live) setAvailable(results.filter((r) => r.available))
    })
    return () => {
      live = false
    }
  }, [key])

  if (!stageEl || !layout) return null
  return createPortal(
    <div className="pointer-events-none absolute inset-0">
      {available.map(({ pathway }) => {
        const anchor = anchors.find((a) => a.id === pathway.anchors[0])
        if (!anchor) return null
        const { left, top } = projectAnchor(anchor.x, anchor.y, layout.rect)
        return (
          <button
            key={pathway.id}
            type="button"
            className="pointer-events-auto absolute h-12 w-12 -translate-x-1/2 -translate-y-1/2 rounded-full focus-visible:outline focus-visible:outline-2 focus-visible:outline-sky-300"
            style={{ left, top }}
            aria-label={pathway.label}
            onClick={() => navigate(pathway.id, { sceneId: config.sceneId, componentId: config.componentId, groupId: config.lcgId }, host)}
          />
        )
      })}
      {import.meta.env.DEV && showAnchors && <AnchorOverlay anchors={anchors} rect={layout.rect} />}
    </div>,
    stageEl,
  )
}
