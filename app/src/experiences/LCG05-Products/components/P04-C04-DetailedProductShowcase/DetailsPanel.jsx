// P04-C04 · Detailed Product Showcase (LCG05). The expanded product text, a
// disclosure controlled by P04-C02's Explore details button. While it is open
// the carousel does not change product; the panel scrolls on its own; Escape
// or Close restores the layout, the scroll position and focus on the button
// that opened it.
import { useCallback, useEffect, useLayoutEffect, useRef } from 'react'
import { getGSAP } from '../../../../core/animation/GSAPController'
import { useScene } from '../../../../core/rendering/SceneContext'
import { scrollToY } from '../../../../core/scrolling/LenisProvider'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import { requestWalkthrough } from '../../products'
import { setProductState, useProductState } from '../../productState'
import { closeDetails, openDetails } from './animation.gsap'
import { content } from './content'
import { sceneConfig } from './scene.config'
import styles from './styles.module.css'

const showCopy = content.approved || import.meta.env.DEV

export default function DetailsPanel() {
  const { stageEl } = useScene()
  const { details } = useProductState()
  const { reducedMotion } = useDeviceProfile()
  const panelRef = useRef(null)
  const headingRef = useRef(null)
  const returnY = useRef(null)
  const open = details !== null && showCopy
  const product = open ? content.products[details] : null

  const close = useCallback(() => {
    setProductState({ details: null })
    if (returnY.current !== null) scrollToY(returnY.current, { immediate: true })
    requestAnimationFrame(() => stageEl?.querySelector('[data-explore]')?.focus({ preventScroll: true }))
  }, [stageEl])

  // Opening: remember the scroll position, shrink the art, focus the heading.
  useLayoutEffect(() => {
    if (!open || !stageEl || !panelRef.current) return undefined
    const { gsap } = getGSAP()
    // In the 3D world the story is a hidden texture source: nothing to shrink.
    const art = stageEl.querySelector('[data-world-host]') ? null : stageEl.querySelector('svg')
    returnY.current = window.scrollY
    const tl = openDetails({ gsap, art, stage: stageEl, panel: panelRef.current, reducedMotion })
    headingRef.current?.focus({ preventScroll: true })
    return () => {
      tl?.kill()
      closeDetails({ gsap, art, reducedMotion })
    }
  }, [open, stageEl, reducedMotion])

  // Escape closes from anywhere on the page.
  useEffect(() => {
    if (!open) return undefined
    const onKey = (e) => {
      if (e.key === 'Escape') close()
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [open, close])

  if (!open) return null
  const [first, ...about] = product.detail
  return (
    <section id={sceneConfig.panelId} ref={panelRef} className={styles.panel} aria-labelledby="p04-c04-name" data-lenis-prevent>
      <button type="button" className={styles.close} onClick={close}>
        {content.close} <span aria-hidden="true">×</span>
      </button>
      {!content.approved && <p className={styles.draft}>Draft copy · not approved for visitors</p>}
      <p className={styles.code} data-line>{product.code}</p>
      <h3 id="p04-c04-name" ref={headingRef} tabIndex={-1} className={styles.name} data-line>{product.name}</h3>
      <p className={styles.tagline} data-line>{product.tagline}</p>
      <p className={styles.text} data-line>{product.summary}</p>
      <p className={styles.text} data-line>{first}</p>
      <h4 className={styles.about} data-line>{content.about}</h4>
      {about.map((t) => (
        <p key={t.slice(0, 24)} className={styles.text} data-line>{t}</p>
      ))}
      <div className={styles.actions} data-line>
        <button type="button" className={styles.primary} onClick={() => requestWalkthrough(product)}>
          {content.walkthrough} <span aria-hidden="true">→</span>
        </button>
      </div>
    </section>
  )
}
