// Development-only markers for every interaction anchor of a scene, placed with
// the same projection as the real buttons, to check alignment against the render.
import { projectAnchor } from '../core/responsive/ViewportManager'

export default function AnchorOverlay({ anchors, rect }) {
  if (!rect) return null
  return (
    <>
      <div
        className="absolute border border-dashed border-amber-300/50"
        style={{ left: rect.x, top: rect.y, width: rect.width, height: rect.height }}
      />
      {anchors.map((a) => {
        const { left, top } = projectAnchor(a.x, a.y, rect)
        return (
          <div key={a.id} className="absolute -translate-x-1/2 -translate-y-1/2" style={{ left, top }}>
            <div className="h-3 w-3 rounded-full border-2 border-amber-300 bg-amber-300/30" />
            <span className="absolute left-4 top-[-4px] whitespace-nowrap rounded bg-black/70 px-1 font-mono text-[10px] text-amber-200">
              {a.id}{a.visible === false ? ' (behind)' : ''}
            </span>
          </div>
        )
      })}
    </>
  )
}
