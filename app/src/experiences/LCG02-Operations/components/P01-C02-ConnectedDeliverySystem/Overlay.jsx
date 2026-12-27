// P01-C02 · Connected delivery system (LCG02). HTML text over the pinned stage.
// The labels follow the parts: labels.json holds their place in the pictures,
// written by delivery_s01_v002.py. A route button scrolls to its route.
import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { getGSAP } from '../../../../core/animation/GSAPController'
import { useScene } from '../../../../core/rendering/SceneContext'
import { scrollToY } from '../../../../core/scrolling/LenisProvider'
import { getScrollState, onProgress } from '../../../../core/scrolling/ScrollManager'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import { useSceneText } from '../../../../hooks/cinematic/useSceneText'
import { createAnimation, HOLD, ROUTES, routeAt } from './animation.gsap'
import { content } from './content'
import labels from './labels.json'
import { sceneConfig } from './scene.config'
import styles from './styles.module.css'

const STILL = 0.95 // reduced motion shows the picture with all four parts in and lit
const EDGE = 16 // px between a label and the edge of the screen

function placeLabels(root, rect, kind, progress) {
  if (!root || !rect) return
  for (const el of root.querySelectorAll('[data-label]')) {
    const path = labels[kind][el.dataset.label]
    const at = progress * (path.length - 1)
    const from = path[Math.floor(at)]
    const to = path[Math.ceil(at)]
    const point = from.map((v, i) => v + (to[i] - v) * (at % 1))
    // A label stays inside the screen when its part leaves it.
    const inside = (v, half, size) => Math.min(size - half - EDGE, Math.max(half + EDGE, v))
    el.style.left = `${inside(rect.x + point[0] * rect.width, el.offsetWidth / 2, root.clientWidth)}px`
    el.style.top = `${inside(rect.y + point[1] * rect.height, el.offsetHeight / 2, root.clientHeight)}px`
  }
}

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
  const { layout } = useScene()
  const { mobile, reducedMotion } = useDeviceProfile()
  const place = useRef(() => {})
  const createTimeline = useCallback((args) => {
    const timeline = createAnimation(args)
    return timeline.eventCallback('onUpdate', () => place.current(timeline.progress()))
  }, [])
  const { ref, visible, stageEl } = useSceneText(createTimeline)
  const [scrolled, setScrolled] = useState(() => routeAt(getScrollState(sceneConfig.sceneId).progress))
  const active = reducedMotion ? ROUTES.length : scrolled

  useLayoutEffect(() => {
    place.current = (progress) => placeLabels(ref.current, layout?.rect, mobile ? 'mobile' : 'desktop', progress)
    if (visible) place.current(reducedMotion ? STILL : getScrollState(sceneConfig.sceneId).progress)
  }, [ref, layout, mobile, reducedMotion, visible])

  useEffect(() => onProgress(sceneConfig.sceneId, (p) => setScrolled(routeAt(p))), [])

  if (!visible) return null
  const state = (i) => {
    if (active === ROUTES.length || active === i) return 'active'
    return i < active ? 'done' : 'waiting'
  }
  return createPortal(
    <div ref={ref} className={styles.overlay} data-story-text>
      <div className={styles.shade} />
      <div aria-hidden="true" data-fade>
        <span className={styles.centre} data-label="centre">{content.centre}</span>
        {content.routes.map(({ anchor, text }) => (
          <span key={anchor} className={styles.label} data-label={anchor}>{text}</span>
        ))}
      </div>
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
