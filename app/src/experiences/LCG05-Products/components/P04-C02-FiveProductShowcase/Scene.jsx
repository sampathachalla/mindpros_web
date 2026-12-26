// P04-C02 · Five Product Showcase (LCG05). The pinned stage with the
// rendered film of the products. Scroll position chooses the product: index = floor(p × 5).
// Visitors see it only once its manifest is ACTIVE; development always shows it.
import { useEffect, useLayoutEffect, useRef } from 'react'
import { getGSAP } from '../../../../core/animation/GSAPController'
import { setActiveScene } from '../../../../core/navigation/SceneManager'
import { useScene } from '../../../../core/rendering/SceneContext'
import { onProgress } from '../../../../core/scrolling/ScrollManager'
import { useDeviceProfile, useSceneScroll } from '../../../../hooks/cinematic/useCinematic'
import ProductFilm from '../../ProductFilm'
import { PRODUCTS } from '../../products'
import { getProductState, setProductState, useProductState } from '../../productState'
import { PIN_MIN_HEIGHT, scrollConfig, unpinnedScrollConfig } from './scroll.config'
import styles from './styles.module.css'

const N = PRODUCTS.length

function isLive(manifest) {
  return manifest?.status === 'ACTIVE' || import.meta.env.DEV
}

export default function Scene({ children }) {
  const { config, manifest, setStageEl } = useScene()
  const { reducedMotion, mobile } = useDeviceProfile()
  const { index, paused } = useProductState()
  const ref = useRef(null)
  const live = isLive(manifest)
  const short = typeof window !== 'undefined' && window.innerHeight < PIN_MIN_HEIGHT
  const pinned = live && !mobile && !short
  // Pinned with full motion the scroll plays the film; otherwise it stands in its own box.
  const world = pinned && !reducedMotion
  useSceneScroll(config.sceneId, ref, pinned ? scrollConfig : unpinnedScrollConfig, pinned)

  // Scroll chooses the product, except while Explore details (P04-C04) is open.
  useEffect(() => {
    if (!pinned) return undefined
    return onProgress(config.sceneId, (p) => {
      if (getProductState().details !== null) return
      setProductState({ index: Math.min(N - 1, Math.floor(p * N)) })
    })
  }, [pinned, config.sceneId])

  // Hand-offs, scrubbed by the scroll (pinned layout only):
  //   in  — the artwork rises and brightens as the categories (P04-C03) recede;
  //   out — after the last product, the picture dims away while P04-C05's
  //         network gathers the five miniatures (TR05).
  useLayoutEffect(() => {
    const stage = ref.current
    const section = stage?.closest('section')
    const host = stage?.querySelector('[data-world-host]')
    if (!world || !section || !host) return undefined
    const { gsap } = getGSAP()
    const ctx = gsap.context(() => {
      // The film stays at full brightness while it is on screen: a
      // see-through film lets the navy stage show through and washes it out.
      // It only rises in, and fades once the section is leaving.
      gsap.fromTo(host, { y: 90 }, {
        y: 0,
        ease: 'none',
        scrollTrigger: { trigger: section, start: 'top bottom', end: 'top top', scrub: 0.8, refreshPriority: -1 },
      })
      gsap.fromTo(host, { opacity: 1 }, {
        opacity: 0,
        ease: 'none',
        immediateRender: false,
        // refreshPriority -1: measured after the pin (created later, in
        // useSceneScroll) has added its length, so "the section's bottom" is the
        // real one. Without it the fade fired during the products and the 3D
        // world vanished (measured in Chrome: opacity 0 at product 4).
        scrollTrigger: { trigger: section, start: 'bottom 40%', end: 'bottom top', scrub: 0.8, refreshPriority: -1 },
      })
    }, stage)
    // Re-measure once the pin exists (it is created in a later effect).
    const refresh = requestAnimationFrame(() => getGSAP().ScrollTrigger?.refresh())
    return () => {
      cancelAnimationFrame(refresh)
      ctx.revert()
    }
  }, [world, live])

  useEffect(() => {
    const el = ref.current
    setStageEl(el)
    if (!el || typeof IntersectionObserver === 'undefined') return undefined
    const io = new IntersectionObserver(([entry]) => {
      if (entry.intersectionRatio >= 0.5) setActiveScene(config.sceneId)
    }, { threshold: [0, 0.5] })
    io.observe(el)
    return () => io.disconnect()
  }, [config.sceneId, setStageEl])

  return (
    <div
      ref={ref}
      data-scene-stage={config.sceneId}
      className={live ? `${styles.stage} ${pinned ? '' : styles.stacked}` : 'hidden'}
      style={{ '--accent': PRODUCTS[index].art.color.main, '--accent-light': PRODUCTS[index].art.color.light }}
    >
      {live && !world && (
        <div className={styles.art}>
          <ProductFilm sceneId={config.sceneId} index={index} alone still={paused || reducedMotion} />
        </div>
      )}
      {world && (
        <div data-world-host className={styles.worldHost}>
          <ProductFilm sceneId={config.sceneId} index={index} />
        </div>
      )}
      {children}
    </div>
  )
}
