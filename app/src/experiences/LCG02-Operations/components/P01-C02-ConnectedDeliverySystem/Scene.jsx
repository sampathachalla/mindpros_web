// P01-C02 · Connected delivery system (LCG02). Cinematic media; playback and scrolling come from the shared core.
import SceneStage from '../../../../core/rendering/SceneStage'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import { scrollConfig, stillScrollConfig } from './scroll.config'

export default function Scene() {
  const { reducedMotion } = useDeviceProfile()
  return <SceneStage scroll={reducedMotion ? stillScrollConfig : scrollConfig} />
}
