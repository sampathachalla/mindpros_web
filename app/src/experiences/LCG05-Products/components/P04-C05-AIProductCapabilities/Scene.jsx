// P04-C05 · AI Product Capabilities (LCG05). Copy beside the rendered film of
// the AI05 network, which drifts at its own depth, then the four capabilities
// as a numbered row on hairlines, each column with its own film and at a
// slightly different depth (parallax.js). The films follow the scroll by
// themselves (SectionFilm). Visitors see it only once its manifest is ACTIVE;
// development always shows it.
import { useRef } from 'react'
import { useScene } from '../../../../core/rendering/SceneContext'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import editorial from '../../editorial.module.css'
import { useParallax } from '../../parallax'
import SectionFilm from '../../SectionFilm'
import { content } from './content'
import styles from './styles.module.css'

const FILMS = ['ai01', 'ai02', 'ai03', 'ai04']

export default function Scene({ children }) {
  const { config, manifest } = useScene()
  const { reducedMotion } = useDeviceProfile()
  const ref = useRef(null)
  const live = manifest?.status === 'ACTIVE' || import.meta.env.DEV
  useParallax(ref, { enabled: live && !reducedMotion })

  if (!live) return null
  return (
    <div ref={ref} data-scene-stage={config.sceneId} className={`${editorial.section} ${styles.stage}`}>
      <div className={styles.top}>
        {children}
        <div className={styles.networkWrap} data-speed="0.14">
          <SectionFilm name="net" className={styles.soft} />
        </div>
      </div>
      <ol className={styles.caps}>
        {content.capabilities.map((c, i) => (
          <li key={c.id} className={styles.cap} data-speed={(0.03 + i * 0.03).toFixed(2)}>
            <span className={editorial.number}>{String(i + 1).padStart(2, '0')}</span>
            <p className={styles.label}>{c.label}</p>
            <SectionFilm name={FILMS[i]} className={styles.capFilm} />
          </li>
        ))}
      </ol>
    </div>
  )
}
