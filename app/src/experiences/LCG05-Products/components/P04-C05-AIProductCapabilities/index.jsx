// P04-C05 · AI Product Capabilities (LCG05). Component entry point.
import { SceneProvider } from '../../../../core/rendering/SceneContext'
import Overlay from './Overlay'
import Scene from './Scene'
import { sceneConfig } from './scene.config'
import styles from './styles.module.css'

export default function AIProductCapabilities() {
  return (
    <SceneProvider config={sceneConfig}>
      <section
        id={sceneConfig.anchorId}
        className={styles.root}
        data-component-id={sceneConfig.componentId}
        data-lcg-id={sceneConfig.lcgId}
        aria-label={sceneConfig.name}
      >
        <Scene>
          <Overlay />
        </Scene>
      </section>
    </SceneProvider>
  )
}
