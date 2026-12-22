// Text overlays placed over the stage in rendered-frame coordinates, so they
// stay attached to the same spot of the render at every viewport size.
import { createPortal } from 'react-dom'
import { useScene } from '../../core/rendering/SceneContext'
import { projectAnchor } from '../../core/responsive/ViewportManager'

export default function OverlayLayer({ items = [] }) {
  const { stageEl, layout } = useScene()
  if (!items.length || !stageEl || !layout) return null
  return createPortal(
    <div className="pointer-events-none absolute inset-0">
      {items.map((item) => {
        const { left, top } = projectAnchor(item.x, item.y, layout.rect)
        return (
          <p key={item.id} className="absolute max-w-xs text-sm text-slate-100" style={{ left, top }}>
            {item.text}
          </p>
        )
      })}
    </div>,
    stageEl,
  )
}
