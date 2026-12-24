// P04-C02 · Five Product Showcase (LCG05). Component entry point.
import { SceneProvider } from '../../../../core/rendering/SceneContext'
import DetailedProductShowcase from '../P04-C04-DetailedProductShowcase'
import Interactions from './Interactions'
import Overlay from './Overlay'
import Scene from './Scene'
import { sceneConfig } from './scene.config'
import styles from './styles.module.css'

export default function FiveProductShowcase() {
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
          <DetailedProductShowcase />
          <Interactions />
        </Scene>
      </section>
    </SceneProvider>
  )
}
