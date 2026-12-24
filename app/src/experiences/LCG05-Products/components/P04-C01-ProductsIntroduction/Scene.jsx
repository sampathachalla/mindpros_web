// P04-C01 · Products Introduction (LCG05). An editorial opening: running head,
// a two-line display headline whose lines rise out of a mask and then slide in
// opposite directions with the scroll, the body and the link, and an index of
// the five accelerators drifting at staggered depths (parallax.js). Visitors
// see it only once its manifest is ACTIVE; development always shows it.
import { useRef } from 'react'
import { useScene } from '../../../../core/rendering/SceneContext'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import editorial from '../../editorial.module.css'
import { useParallax } from '../../parallax'
import styles from './styles.module.css'

export default function Scene({ children }) {
  const { config, manifest } = useScene()
  const { reducedMotion } = useDeviceProfile()
  const ref = useRef(null)
  const live = manifest?.status === 'ACTIVE' || import.meta.env.DEV
  useParallax(ref, { enabled: live && !reducedMotion })

  if (!live) return null
  return (
    <div ref={ref} data-scene-stage={config.sceneId} className={`${editorial.section} ${styles.stage}`}>
      {/* Twelve fine column lines, far behind the type. */}
      <div className={styles.columns} data-speed="0.25" aria-hidden="true">
        {Array.from({ length: 12 }, (_, i) => <span key={i} />)}
      </div>
      {children}
    </div>
  )
}
