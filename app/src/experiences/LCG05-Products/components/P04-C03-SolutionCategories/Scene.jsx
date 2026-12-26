// P04-C03 · Solution Categories (LCG05). The section body with its parallax.
// Each category's film follows the scroll by itself (SectionFilm). Visitors see
// the section only once its manifest is ACTIVE; development always shows it.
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
      {children}
    </div>
  )
}
