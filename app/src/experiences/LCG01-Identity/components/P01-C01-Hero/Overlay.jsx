// P01-C01 · Hero (LCG01). HTML text over the pinned stage, moved by the same
// scroll progress as the pictures. Reduced motion shows all of it at once.
import { createPortal } from 'react-dom'
import { getGSAP } from '../../../../core/animation/GSAPController'
import { scrollToY } from '../../../../core/scrolling/LenisProvider'
import { getScrollState } from '../../../../core/scrolling/ScrollManager'
import { useSceneText } from '../../../../hooks/cinematic/useSceneText'
import { createAnimation, HOLD } from './animation.gsap'
import { content } from './content'
import { sceneConfig } from './scene.config'
import styles from './styles.module.css'

export default function Overlay() {
  const { ref, visible, stageEl } = useSceneText(createAnimation)
  // Keyboard focus on a button that is not on screen yet moves the scene to it.
  const showActions = () => {
    const trigger = getGSAP().ScrollTrigger.getById(`scene:${sceneConfig.sceneId}`)
    const { progress } = getScrollState(sceneConfig.sceneId)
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