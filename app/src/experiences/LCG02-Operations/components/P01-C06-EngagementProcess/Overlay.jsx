// P01-C06 · Engagement process (LCG02). HTML text over the pinned stage. The
// scroll position picks the open block; a button scrolls to its block. Reduced
// motion has no scroll scene, so there a button only switches the text.
import { useEffect, useId, useState } from 'react'
import { createPortal } from 'react-dom'
import { getGSAP } from '../../../../core/animation/GSAPController'
import { scrollToY } from '../../../../core/scrolling/LenisProvider'
import { getScrollState, onProgress } from '../../../../core/scrolling/ScrollManager'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import { useSceneText } from '../../../../hooks/cinematic/useSceneText'
import { createAnimation, HOLD, viewAt, VIEWS } from './animation.gsap'
import { content } from './content'
import { sceneConfig } from './scene.config'
import styles from './styles.module.css'

function goTo(view, options) {
  const trigger = getGSAP().ScrollTrigger.getById(`scene:${sceneConfig.sceneId}`)
  if (trigger) scrollToY(trigger.start + (trigger.end - trigger.start) * VIEWS[view].rest, options)
}

// Keyboard focus on a button that is not on screen yet moves the scene to it.
function showView(view) {
  const { progress } = getScrollState(sceneConfig.sceneId)
  if (progress < HOLD.from || progress > HOLD.to) goTo(view, { immediate: true })
}

export default function Overlay() {
  const { ref, visible, stageEl } = useSceneText(createAnimation)
  const { reducedMotion } = useDeviceProfile()
  const [view, setView] = useState(() => viewAt(getScrollState(sceneConfig.sceneId).progress))
  const id = useId()

  useEffect(() => {
    if (reducedMotion) return undefined
    return onProgress(sceneConfig.sceneId, (p) => setView(viewAt(p)))
  }, [reducedMotion])

  if (!visible) return null
  const button = (index, panel) => ({
    type: 'button',
    'aria-expanded': view === index,
    'aria-controls': panel,
    onClick: () => (reducedMotion ? setView(index) : goTo(index)),
    onFocus: () => !reducedMotion && showView(index),
  })
  return createPortal(
    <div ref={ref} className={styles.overlay} data-story-text>
      <div className={styles.shade} />
      <div className={styles.copy} data-copy>
        <button {...button(0, `${id}-0`)} className={styles.section} data-eyebrow>{content.eyebrow}</button>
        <h2 className={styles.headline}>
          {content.headline.map((line) => (
            <span key={line} className={styles.mask}><span data-line>{line}</span></span>
          ))}
        </h2>
        <div id={`${id}-0`} className={styles.panel} data-open={view === 0} data-intro>
          <p className={styles.intro}>{content.intro}</p>
        </div>
        <ol className={styles.blocks}>
          {content.blocks.map(({ label, title, body }, i) => (
            <li key={title} className={styles.block} data-active={view === i + 1} data-block>
              <h3>
                <button {...button(i + 1, `${id}-${i + 1}`)} className={styles.choice}>
                  <span className={styles.label}>{label}</span>
                  <span className={styles.title}>{title}</span>
                </button>
              </h3>
              <div id={`${id}-${i + 1}`} className={styles.panel} data-open={view === i + 1}>
                <p className={styles.body}>{body}</p>
              </div>
            </li>
          ))}
        </ol>
      </div>
    </div>,
    stageEl,
  )
}
