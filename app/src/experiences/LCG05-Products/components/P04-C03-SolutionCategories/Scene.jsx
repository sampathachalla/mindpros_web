// P04-C03 · Solution Categories (LCG05). The section body. It owns the
// illustration motion (built row by row as the section scrolls, scroll.config.js)
// and the parallax, and hands the motion to its children, which are given as a
// function of it. Visitors see the section only once its manifest is ACTIVE;
// development always shows it.
import { useRef } from 'react'
import { useScene } from '../../../../core/rendering/SceneContext'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import editorial from '../../editorial.module.css'
import { useParallax } from '../../parallax'
import { useSectionMotion } from '../../useSectionMotion'
import { buildMotion } from './animation.gsap'
import { scrollConfig } from './scroll.config'
import styles from './styles.module.css'

export default function Scene({ children }) {
  const { config, manifest } = useScene()
  const { reducedMotion } = useDeviceProfile()
  const ref = useRef(null)
  const live = manifest?.status === 'ACTIVE' || import.meta.env.DEV
  const motion = useSectionMotion(ref, buildMotion, { reducedMotion, enabled: live, scroll: scrollConfig, id: config.sceneId })
  useParallax(ref, { enabled: live && !reducedMotion })

  if (!live) return null
  return (
    <div ref={ref} data-scene-stage={config.sceneId} className={`${editorial.section} ${styles.stage}`}>
      {children(motion)}
    </div>
  )
}
