// P04-C02 · Five Product Showcase (LCG05). The pinned stage with the live
// product artwork. Scroll position chooses the product: index = floor(p × 5).
// Visitors see it only once its manifest is ACTIVE; development always shows it.
import { Suspense, lazy, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { getGSAP } from '../../../../core/animation/GSAPController'
import { setActiveScene } from '../../../../core/navigation/SceneManager'
import { useScene } from '../../../../core/rendering/SceneContext'
import { onProgress } from '../../../../core/scrolling/ScrollManager'
import { useDeviceProfile, useSceneScroll } from '../../../../hooks/cinematic/useCinematic'
import { bindPointerDepth } from '../../depth'
import ProductStage from '../../ProductStage'
import { PRODUCTS } from '../../products'
import { getProductState, setProductState, useProductState } from '../../productState'
import { PIN_MIN_HEIGHT, scrollConfig, unpinnedScrollConfig } from './scroll.config'
import styles from './styles.module.css'

// The real-time 3D device world (three.js), fetched only where it is used.
const DeviceWorld = lazy(() => import('../../world/DeviceWorld'))

const N = PRODUCTS.length

function isLive(manifest) {
  return manifest?.status === 'ACTIVE' || import.meta.env.DEV
}

function hasWebGL() {
  try {
    return Boolean(document.createElement('canvas').getContext('webgl2'))
  } catch {
    return false
  }
}

export default function Scene({ children }) {
  const { config, manifest, setStageEl } = useScene()
  const { reducedMotion, mobile } = useDeviceProfile()
  const { index, paused } = useProductState()
  const ref = useRef(null)
  const [active, setActive] = useState(false)
  const live = isLive(manifest)
  const short = typeof window !== 'undefined' && window.innerHeight < PIN_MIN_HEIGHT
  const pinned = live && !mobile && !short
  // Desktop, pinned, full motion and WebGL: the 3D world. Otherwise (and if
  // WebGL fails) the flat 2D stage.
  const [webgl] = useState(() => typeof document !== 'undefined' && hasWebGL())
  const [worldFailed, setWorldFailed] = useState(false)
  const world = pinned && !reducedMotion && webgl && !worldFailed
  useSceneScroll(config.sceneId, ref, pinned ? scrollConfig : unpinnedScrollConfig, pinned)

  // Scroll chooses the product, except while Explore details (P04-C04) is open.
  // In the flat pinned stage the scroll also plays each product's story: it
  // runs across the first 85 percent of the product's stretch.
  const pos = useRef(0)
  useEffect(() => {
    if (!pinned) return undefined
    return onProgress(config.sceneId, (p) => {
      if (getProductState().details !== null) return
      pos.current = p
      setProductState({ index: Math.min(N - 1, Math.floor(p * N)) })
    })
  }, [pinned, config.sceneId])
  const scrub = useMemo(() => (pinned ? () => {
    const k = Math.min(N - 1, Math.floor(pos.current * N))
    return { k, p: Math.min(1, Math.max(0, (pos.current * N - k) / 0.85)) }
  } : null), [pinned])

  // Scroll camera: inside each product's stretch of the pin the camera pushes
  // in by 4.5 percent and rises a little, orbits a few degrees around the
  // product in 3D, and the key light crosses the glass. The mouse adds a
  // little parallax: the objects move more than the far dot field. Frozen
  // while Explore details is open; off for reduced motion.
  useEffect(() => {
    const stage = ref.current
    const art = stage?.querySelector('svg')
    const cam = stage?.querySelector('[data-camera]')
    const light = stage?.querySelector('[data-keylight]')
    if (world || !pinned || reducedMotion || !art || !cam || !light) return undefined
    const { gsap } = getGSAP()
    gsap.set(cam, { svgOrigin: '800 450' })
    gsap.set(art, { transformPerspective: 1600, transformOrigin: '50% 50%' })
    const ease = { duration: 0.7, ease: 'power2.out' }
    const scale = gsap.quickTo(cam, 'scale', ease)
    const y = gsap.quickTo(cam, 'y', ease)
    const lx = gsap.quickTo(light, 'x', ease)
    const ry = gsap.quickTo(art, 'rotationY', ease)
    const rx = gsap.quickTo(art, 'rotationX', ease)
    const off = onProgress(config.sceneId, (p) => {
      if (getProductState().details !== null) return
      const i = Math.min(N - 1, Math.floor(p * N))
      const local = Math.max(0, Math.min(1, p * N - i))
      scale(1 + 0.045 * local)
      y(-14 * local)
      lx(-420 + 840 * local)
      ry(-5 + 10 * local)
      rx(5 - 3 * local)
    })
    const offPointer = bindPointerDepth(stage, [
      { el: cam, x: 14 },
      ...[...stage.querySelectorAll('[data-depth="far"]')].map((f) => ({ el: f, x: -10, y: -6 })),
    ])
    return () => {
      off()
      offPointer()
      gsap.set([cam, light, art, ...stage.querySelectorAll('[data-depth="far"]')], { clearProps: 'transform' })
    }
  }, [world, pinned, reducedMotion, config.sceneId, live])

  // Hand-offs, scrubbed by the scroll (pinned layout only):
  //   in  — the artwork rises and brightens as the categories (P04-C03) recede;
  //   out — after the last product, the picture dims away while P04-C05's
  //         network gathers the five miniatures (TR05).
  useLayoutEffect(() => {
    const stage = ref.current
    const section = stage?.closest('section')
    // In 3D the whole world host rises in and dims out instead of the SVG.
    const host = stage?.querySelector('[data-world-host]')
    const art = host ?? stage?.querySelector('svg')
    const cam = host ?? stage?.querySelector('[data-camera]')
    if (!pinned || reducedMotion || !section || !art || !cam) return undefined
    const { gsap } = getGSAP()
    const ctx = gsap.context(() => {
      // In 3D the picture stays at full brightness while it is on screen: a
      // see-through world lets the navy stage show through and washes it out.
      // It only rises in, and fades once the section is leaving.
      gsap.fromTo(art, { opacity: host ? 1 : 0.2, y: 90 }, {
        opacity: 1,
        y: 0,
        ease: 'none',
        scrollTrigger: { trigger: section, start: 'top bottom', end: 'top top', scrub: 0.8, refreshPriority: -1 },
      })
      gsap.fromTo(cam, { opacity: 1 }, {
        opacity: host ? 0 : 0.12,
        ease: 'none',
        immediateRender: false,
        // refreshPriority -1: measured after the pin (created later, in
        // useSceneScroll) has added its 500vh, so "the section's bottom" is the
        // real one. Without it the fade fired during the products and the 3D
        // world vanished (measured in Chrome: opacity 0 at product 4).
        scrollTrigger: host
          ? { trigger: section, start: 'bottom 40%', end: 'bottom top', scrub: 0.8, refreshPriority: -1 }
          : { trigger: section, start: 'bottom bottom', end: 'bottom 25%', scrub: 0.8, refreshPriority: -1 },
      })
    }, stage)
    // Re-measure once the pin exists (it is created in a later effect).
    const refresh = requestAnimationFrame(() => getGSAP().ScrollTrigger?.refresh())
    return () => {
      cancelAnimationFrame(refresh)
      ctx.revert()
    }
  }, [world, pinned, reducedMotion, live])

  // Motion runs only while the stage is on screen.
  useEffect(() => {
    const el = ref.current
    setStageEl(el)
    if (!el || typeof IntersectionObserver === 'undefined') return undefined
    const io = new IntersectionObserver(([entry]) => {
      setActive(entry.isIntersecting)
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
        <ProductStage
          className={styles.art}
          index={index}
          active={active}
          paused={paused}
          reducedMotion={reducedMotion}
          scrub={scrub}
        />
      )}
      {world && (
        <div data-world-host className={styles.worldHost}>
          <Suspense fallback={null}>
            <DeviceWorld
              sceneId={config.sceneId}
              index={index}
              active={active}
              paused={paused}
              reducedMotion={reducedMotion}
              onFail={() => setWorldFailed(true)}
            />
          </Suspense>
        </div>
      )}
      {children}
    </div>
  )
}
