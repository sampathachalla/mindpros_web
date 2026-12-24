// P05-C01 · Government Introduction (LCG07). HTML text beside the building.
import { useLayoutEffect, useRef } from 'react'
import { getGSAP } from '../../../../core/animation/GSAPController'
import { getScrollState, onProgress } from '../../../../core/scrolling/ScrollManager'
import { createAnimation } from './animation.gsap'
import { content } from './content'
import { sceneConfig } from './scene.config'
import styles from './styles.module.css'

const showCopy = content.approved || import.meta.env.DEV

export default function Overlay({ animated }) {
  const ref = useRef(null)

  useLayoutEffect(() => {
    if (!animated || !ref.current) return undefined
    const { gsap } = getGSAP()
    let off
    const ctx = gsap.context(() => {
      const timeline = createAnimation({ gsap, scope: ref.current })
      timeline.progress(getScrollState(sceneConfig.sceneId).progress)
      off = onProgress(sceneConfig.sceneId, (p) => timeline.progress(p))
    }, ref)
    return () => {
      off?.()
      ctx.revert()
    }
  }, [animated])

  if (!showCopy) return null
  return (
    <div ref={ref} className={styles.copy}>
      <p className={styles.eyebrow} data-eyebrow>{content.eyebrow}</p>
      <h2 className={styles.headline} data-headline>{content.headline}</h2>
      <div data-body>
        <p className={styles.body}>{content.body}</p>
        {/* Leads to P05-C02, which is not built yet. */}
        <button type="button" className={styles.link} disabled>
          {content.cta} <span aria-hidden="true">↓</span>
        </button>
        {!content.approved && <p className={styles.draft}>Draft copy · not approved for visitors</p>}
      </div>
    </div>
  )
}
