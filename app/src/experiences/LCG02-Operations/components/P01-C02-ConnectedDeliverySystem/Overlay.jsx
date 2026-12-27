// P01-C02 · Connected delivery system (LCG02). HTML text over the pinned stage.
// A route button scrolls to its route.
import { useEffect, useState } from 'react'
import { createPortal } from 'react-dom'
import { getGSAP } from '../../../../core/animation/GSAPController'
import { scrollToY } from '../../../../core/scrolling/LenisProvider'
import { getScrollState, onProgress } from '../../../../core/scrolling/ScrollManager'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import { useSceneText } from '../../../../hooks/cinematic/useSceneText'
import { createAnimation, HOLD, ROUTES, routeAt } from './animation.gsap'
import { content } from './content'
import { sceneConfig } from './scene.config'
import styles from './styles.module.css'

function goTo(route, options) {
  const trigger = getGSAP().ScrollTrigger.getById(`scene:${sceneConfig.sceneId}`)
  if (trigger) scrollToY(trigger.start + (trigger.end - trigger.start) * ROUTES[route].rest, options)
}

// Keyboard focus on a button that is not on screen yet moves the scene to it.
function showRoute(route) {
  const { progress } = getScrollState(sceneConfig.sceneId)
  if (progress < HOLD.from || progress > HOLD.to) goTo(route, { immediate: true })
}

export default function Overlay() {
  const { reducedMotion } = useDeviceProfile()
  const { ref, visible, stageEl } = useSceneText(createAnimation)
  const [scrolled, setScrolled] = useState(() => routeAt(getScrollState(sceneConfig.sceneId).progress))
  const active = reducedMotion ? ROUTES.length : scrolled

  useEffect(() => onProgress(sceneConfig.sceneId, (p) => setScrolled(routeAt(p))), [])

  if (!visible) return null
  const state = (i) => {
    if (active === ROUTES.length || active === i) return 'active'
    return i < active ? 'done' : 'waiting'
  }
  return createPortal(
    <div ref={ref} className={styles.overlay} data-story-text>
      <div className={styles.shade} />
      <div className={styles.copy} data-copy data-fade>
        <p className={styles.eyebrow} data-section>{content.section}</p>
        <h2 className={styles.headline}>
          <span className={styles.mask}><span data-line>{content.title}</span></span>
        </h2>
        <p className={styles.subtitle} data-subtitle>{content.subtitle}</p>
        <ul className={styles.routes}>
          {content.routes.map(({ anchor, text }, i) => (
            <li key={anchor} className={styles.route} data-state={state(i)} data-route>
              {/* Reduced motion shows all four routes in one still, so there is nothing to scroll to. */}
              {reducedMotion ? text : (
                <button
                  type="button"
                  aria-current={active === i ? 'step' : undefined}
                  onClick={() => goTo(i)}
                  onFocus={() => showRoute(i)}
                >
                  {text}
                </button>
              )}
            </li>
          ))}
        </ul>
        <p className={styles.closing} data-closing>{content.closing}</p>
      </div>
    </div>,
    stageEl,
  )
}
