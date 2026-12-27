// P04-C05 · AI Product Capabilities (LCG05). Copy beside the rendered film of
// the AI05 network, which drifts at its own depth and plays by itself
// (SectionFilm), then the four capabilities as a numbered row on hairlines, each
// with its flat line drawing in the page's own style (art.js), which builds once
// the row comes on screen and then keeps a quiet loop (animation.gsap.js).
// Visitors see it only once its manifest is ACTIVE; development always shows it.
import { useId, useMemo, useRef } from 'react'
import { useScene } from '../../../../core/rendering/SceneContext'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import editorial from '../../editorial.module.css'
import { useParallax } from '../../parallax'
import SectionFilm from '../../SectionFilm'
import { useSectionMotion } from '../../useSectionMotion'
import { buildCards } from './animation.gsap'
import { CAPABILITY_ART } from './art'
import { content } from './content'
import styles from './styles.module.css'

export default function Scene({ children }) {
  const { config, manifest } = useScene()
  const { reducedMotion } = useDeviceProfile()
  const ref = useRef(null)
  const caps = useRef(null)
  const uid = `p04c05${useId().replace(/[^a-zA-Z0-9]/g, '')}`
  const capMarkup = useMemo(() => CAPABILITY_ART.map((art, i) => art(`${uid}c${i}`)), [uid])
  const live = manifest?.status === 'ACTIVE' || import.meta.env.DEV
  useParallax(ref, { enabled: live && !reducedMotion })
  useSectionMotion(caps, buildCards, { reducedMotion, enabled: live, id: `${config.sceneId}-caps` })

  if (!live) return null
  return (
    <div ref={ref} data-scene-stage={config.sceneId} className={`${editorial.section} ${styles.stage}`}>
      <div className={styles.top}>
        {children}
        <div className={styles.networkWrap} data-speed="0.14">
          <SectionFilm name="net" />
        </div>
      </div>
      <ol ref={caps} className={styles.caps}>
        {content.capabilities.map((c, i) => (
          <li key={c.id} className={styles.cap} data-cap={i}>
            <span className={editorial.number} data-story-text>{String(i + 1).padStart(2, '0')}</span>
            <p className={styles.label} data-story-text>{c.label}</p>
            <svg className={styles.capArt} viewBox="0 0 320 200" aria-hidden="true" dangerouslySetInnerHTML={{ __html: capMarkup[i] }} />
          </li>
        ))}
      </ol>
    </div>
  )
}
