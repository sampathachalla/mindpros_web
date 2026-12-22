// P01-C02 · Connected Delivery System (LCG02). Component entry point.
// Status: PENDING. No rendered assets, content or production animation yet.
import Scene from './Scene'
import Overlay from './Overlay'
import Content from './Content.jsx'
import Interactions from './Interactions'
import { SceneProvider } from '../../../../core/rendering/SceneContext'
import { sceneConfig } from './scene.config'
import styles from './styles.module.css'

export default function C_P01_C02() {
  return (
    <SceneProvider config={sceneConfig}>
      <section
        id={sceneConfig.anchorId}
        className={styles.root}
        data-component-id={sceneConfig.componentId}
        data-lcg-id={sceneConfig.lcgId}
        data-status={sceneConfig.status}
        aria-label={sceneConfig.name}
      >
        <Scene />
        <Overlay />
        <Content />
        <Interactions />
      </section>
    </SceneProvider>
  )
}
