// P06-C06 · Working relationship (LCG02). Component entry point.
import JoinedSection from '../../../../core/rendering/JoinedSection'
import { SceneProvider } from '../../../../core/rendering/SceneContext'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import Overlay from './Overlay'
import Scene from './Scene'
import { phoneConfig, sceneConfig } from './scene.config'
import styles from './styles.module.css'

export default function WorkingRelationship() {
  const { mobile } = useDeviceProfile()
  return (
    <SceneProvider config={mobile ? phoneConfig : sceneConfig}>
      <JoinedSection
        id={sceneConfig.anchorId}
        className={styles.root}
        data-component-id={sceneConfig.componentId}
        data-lcg-id={sceneConfig.lcgId}
        aria-label={sceneConfig.name}
      >
        <Scene />
        <Overlay />
      </JoinedSection>
    </SceneProvider>
  )
}
