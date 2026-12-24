// P04-C03 · Solution Categories (LCG05). Component entry point.
import { SceneProvider } from '../../../../core/rendering/SceneContext'
import Interactions from './Interactions'
import Overlay from './Overlay'
import Scene from './Scene'
import { sceneConfig } from './scene.config'
import styles from './styles.module.css'

export default function SolutionCategories() {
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
          {(motion) => (
            <>
              <Overlay />
              <Interactions motion={motion} />
            </>
          )}
        </Scene>
      </section>
    </SceneProvider>
  )
}
