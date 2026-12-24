// P05-C01 · Government Introduction (LCG07). Component entry point.
import { SceneProvider } from '../../../../core/rendering/SceneContext'
import Scene from './Scene'
import { sceneConfig } from './scene.config'
import styles from './styles.module.css'

export default function GovernmentIntroduction() {
  return (
    <SceneProvider config={sceneConfig}>
      <section
        id={sceneConfig.anchorId}
        className={styles.root}
        data-component-id={sceneConfig.componentId}
        data-lcg-id={sceneConfig.lcgId}
        aria-label={sceneConfig.name}
      >
        <Scene />
      </section>
    </SceneProvider>
  )
}
