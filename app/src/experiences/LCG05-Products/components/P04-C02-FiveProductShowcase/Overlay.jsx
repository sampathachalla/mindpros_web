// P04-C02 · Five Product Showcase (LCG05). Live text over the stage: Back to
// workstation top left, 01 / 05 top right, the product summary in the left 40%
// with Explore details → and Request walkthrough →, and a pause control.
import { useLayoutEffect, useRef } from 'react'
import { getGSAP } from '../../../../core/animation/GSAPController'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import { requestWalkthrough } from '../../products'
import { sceneConfig as detailsConfig } from '../P04-C04-DetailedProductShowcase/scene.config'
import { setProductState, useProductState } from '../../productState'
import { animateCopy } from './animation.gsap'
import { content } from './content'
import styles from './styles.module.css'

const showCopy = content.approved || import.meta.env.DEV

export default function Overlay() {
  const { index, paused, details } = useProductState()
  const { reducedMotion } = useDeviceProfile()
  const ref = useRef(null)
  const product = content.products[index]
  const total = content.products.length

  useLayoutEffect(() => {
    if (!ref.current) return undefined
    const { gsap } = getGSAP()
    const ctx = gsap.context(() => animateCopy({ gsap, scope: ref.current, reducedMotion }), ref)
    return () => ctx.revert()
  }, [index, reducedMotion])

  return (
    <div className={styles.overlay}>
      <a className={styles.back} href={`${import.meta.env.BASE_URL}#phase00`}>
        <span aria-hidden="true">←</span> {content.back}
      </a>
      <p className={styles.counter} aria-live="polite">
        <span>{String(index + 1).padStart(2, '0')}</span> / {String(total).padStart(2, '0')}
        <span className="sr-only">: {product.name}</span>
      </p>
      {showCopy && details === null && (
        <div ref={ref} className={styles.copy}>
          {!content.approved && <p className={styles.draft}>Draft copy · not approved for visitors</p>}
          <header className={styles.section}>
            <p className={styles.eyebrow}>{content.section.eyebrow}</p>
            <h2 className={styles.headline}>{content.section.headline}</h2>
            <p className={styles.lead}>{content.section.lead}</p>
          </header>
          <article className={styles.product} aria-labelledby="p04-c02-name">
            <p className={styles.code} data-line>{product.code}</p>
            <h3 id="p04-c02-name" className={styles.name} data-line>{product.name}</h3>
            <p className={styles.tagline} data-line>{product.tagline}</p>
            <p className={styles.summary} data-line>{product.summary}</p>
            <div className={styles.actions} data-line>
              <button
                type="button"
                className={styles.primary}
                aria-expanded={details === index}
                aria-controls={detailsConfig.panelId}
                data-explore
                onClick={() => setProductState({ details: index })}
              >
                {content.explore} <span aria-hidden="true">→</span>
              </button>
              <button type="button" className={styles.secondary} onClick={() => requestWalkthrough(product)}>
                {content.walkthrough} <span aria-hidden="true">→</span>
              </button>
            </div>
          </article>
        </div>
      )}
      {!reducedMotion && (
        <button
          type="button"
          className={styles.pause}
          aria-pressed={paused}
          onClick={() => setProductState({ paused: !paused })}
        >
          {paused ? content.play : content.pause}
        </button>
      )}
    </div>
  )
}
