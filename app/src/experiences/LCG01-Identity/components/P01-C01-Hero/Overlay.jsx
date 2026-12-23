// P01-C01 · Hero (LCG01). HTML text over the pinned stage, moved by the same
// scroll progress as the pictures. Reduced motion shows all of it at once.
import { useLayoutEffect, useRef } from 'react'
import { createPortal } from 'react-dom'
import { getGSAP } from '../../../../core/animation/GSAPController'
import { isPublishable } from '../../../../core/navigation/SceneManager'
import { useScene } from '../../../../core/rendering/SceneContext'
import { scrollToY } from '../../../../core/scrolling/LenisProvider'
import { getScrollState, onProgress } from '../../../../core/scrolling/ScrollManager'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import { createAnimation, HOLD } from './animation.gsap'
import { content } from './content'
import styles from './styles.module.css'

const JUMP = 0.12 // a bigger step is a jump: go there directly, without playing the skipped text

export default function Overlay() {
  const { config, manifest, stageEl } = useScene()
  const { reducedMotion } = useDeviceProfile()
  const ref = useRef(null)
  const visible = !!stageEl && isPublishable(manifest)

  useLayoutEffect(() => {
    if (!visible || reducedMotion) return undefined
    const { gsap } = getGSAP()
    let off
    const ctx = gsap.context(() => {
      const timeline = createAnimation({ gsap, scope: ref.current })
      timeline.progress(getScrollState(config.sceneId).progress)
      off = onProgress(config.sceneId, (p) => {
        if (Math.abs(p - timeline.progress()) > JUMP) {
          gsap.killTweensOf(timeline)
          timeline.progress(p)
        } else {
          gsap.to(timeline, { progress: p, duration: 0.3, ease: 'power2.out', overwrite: true })
        }
      })
    }, ref)
    return () => {
      off?.()
      ctx.revert()
    }
  }, [visible, reducedMotion, config.sceneId])

  // Keyboard focus on a button that is not on screen yet moves the scene to it.
  const showActions = () => {
    const trigger = getGSAP().ScrollTrigger.getById(`scene:${config.sceneId}`)
    const { progress } = getScrollState(config.sceneId)
    if (trigger && (progress < HOLD.from || progress > HOLD.to)) {
      scrollToY(trigger.start + (trigger.end - trigger.start) * ((HOLD.from + HOLD.to) / 2), { immediate: true })
    }
  }

  if (!visible) return null
  return createPortal(
    <div ref={ref} className={styles.overlay}>
      <div className={styles.shade} />
      <div className={styles.copy} data-copy>
        <p className={styles.eyebrow} data-eyebrow>{content.eyebrow}</p>
        <h1 className={styles.headline}>
          {content.headline.map((line, i) => (
            <span key={line} className={styles.mask}>
              <span className={i ? styles.accent : undefined} data-line>{line}{i ? '' : ' '}</span>
            </span>
          ))}
        </h1>
        <p className={styles.lead} data-lead>{content.lead}</p>
        <p className={styles.paragraph} data-paragraph>{content.paragraph}</p>
        <div className={styles.actions} data-actions onFocus={showActions}>
          {content.actions.map(({ label, arrow, section, primary }) => (
            <a key={label} href={`${import.meta.env.BASE_URL}#${section}`} className={primary ? styles.primary : styles.secondary}>
              {label} <span aria-hidden="true">{arrow}</span>
            </a>
          ))}
        </div>
      </div>
    </div>,
    stageEl,
  )
}