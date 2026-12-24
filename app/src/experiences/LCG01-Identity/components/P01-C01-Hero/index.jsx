// P01-C01 · Hero (LCG01). Component entry point.
import { useEffect, useRef } from 'react'
import { setActiveScene } from '../../../../core/navigation/SceneManager'
import { SceneProvider } from '../../../../core/rendering/SceneContext'
import { getScrollState, onProgress } from '../../../../core/scrolling/ScrollManager'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import Overlay from './Overlay'
import Scene from './Scene'
import { phoneConfig, sceneConfig } from './scene.config'
import styles from './styles.module.css'

// fromDesk: on the homepage the camera arrives from the desk, so the Hero lies
// over that picture and shows from its own first scroll step.
export default function Hero({ fromDesk = false }) {
  const { mobile, reducedMotion } = useDeviceProfile()
  const root = useRef(null)
  const over = fromDesk && !reducedMotion

  useEffect(() => {
    if (!over) return undefined
    const el = root.current
    const show = (p) => {
      el.toggleAttribute('data-waiting', !(p > 0))
      if (p > 0 && p < 1) setActiveScene(sceneConfig.sceneId)
    }
    show(getScrollState(sceneConfig.sceneId).progress)
    const off = onProgress(sceneConfig.sceneId, show)
    return () => {
      off()
      el.removeAttribute('data-waiting')
    }
  }, [over])

  return (
    <SceneProvider config={mobile ? phoneConfig : sceneConfig}>
      <section
        ref={root}
        id={sceneConfig.anchorId}
        className={`${styles.root} ${over ? 'mp-after-desk' : ''}`}
        data-waiting={over ? '' : undefined}
        data-component-id={sceneConfig.componentId}
        data-lcg-id={sceneConfig.lcgId}
        aria-label={sceneConfig.name}
      >
        <Scene />
        <Overlay />
      </section>
    </SceneProvider>
  )
}