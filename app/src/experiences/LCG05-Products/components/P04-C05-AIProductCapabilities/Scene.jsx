// P04-C05 · AI Product Capabilities (LCG05). Copy beside the AI05 network
// drawing, which drifts at its own depth, then the four capabilities as a
// numbered row on hairlines, each column at a slightly different depth
// (parallax.js). The network and capability drawings build with the scroll
// (animation.gsap.js). Visitors see it only once its manifest is ACTIVE;
// development always shows it.
import { useId, useMemo, useRef } from 'react'
import { useScene } from '../../../../core/rendering/SceneContext'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import editorial from '../../editorial.module.css'
import { useParallax } from '../../parallax'
import { useSectionMotion } from '../../useSectionMotion'
import { buildMotion } from './animation.gsap'
import { CAPABILITY_ART, network } from './art'
import { content } from './content'
import { scrollConfig } from './scroll.config'
import styles from './styles.module.css'

export default function Scene({ children }) {
  const { config, manifest } = useScene()
  const { reducedMotion } = useDeviceProfile()
  const ref = useRef(null)
  const uid = `p04c05${useId().replace(/[^a-zA-Z0-9]/g, '')}`
  const netMarkup = useMemo(() => network(uid, content.products), [uid])
  const capMarkup = useMemo(() => CAPABILITY_ART.map((art, i) => art(`${uid}c${i}`)), [uid])
  const live = manifest?.status === 'ACTIVE' || import.meta.env.DEV
  useSectionMotion(ref, buildMotion, { reducedMotion, enabled: live, scroll: scrollConfig, id: config.sceneId })
  useParallax(ref, { enabled: live && !reducedMotion })

  if (!live) return null
  return (
    <div ref={ref} data-scene-stage={config.sceneId} className={`${editorial.section} ${styles.stage}`}>
      <div className={styles.top}>
        {children}
        <div className={styles.networkWrap} data-speed="0.14">
          <svg
            className={styles.network}
            data-network
            viewBox="0 0 800 520"
            aria-hidden="true"
            dangerouslySetInnerHTML={{ __html: netMarkup }}
          />
        </div>
      </div>
      <ol className={styles.caps}>
        {content.capabilities.map((c, i) => (
          <li key={c.id} className={styles.cap} data-cap={i} data-speed={(0.03 + i * 0.03).toFixed(2)}>
            <span className={editorial.number}>{String(i + 1).padStart(2, '0')}</span>
            <p className={styles.label}>{c.label}</p>
            <svg viewBox="0 0 320 200" aria-hidden="true" dangerouslySetInnerHTML={{ __html: capMarkup[i] }} />
          </li>
        ))}
      </ol>
    </div>
  )
}
