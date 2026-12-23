// P01-C01 · Hero (LCG01). Component entry point.
import { SceneProvider } from '../../../../core/rendering/SceneContext'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import Overlay from './Overlay'
import Scene from './Scene'
import { phoneConfig, sceneConfig } from './scene.config'
import styles from './styles.module.css'

export default function Hero() {
  const { mobile } = useDeviceProfile()
  return (
    <SceneProvider config={mobile ? phoneConfig : sceneConfig}>
      <section
        id={sceneConfig.anchorId}
        className={styles.root}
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