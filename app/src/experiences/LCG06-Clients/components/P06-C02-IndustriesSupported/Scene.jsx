// P06-C02 · Industries Supported (LCG06). Cinematic media for this component.
// Playback, scrolling and loading come from the shared core; this file only
// passes this component's configuration in.
import SceneStage from '../../../../core/rendering/SceneStage'
import { scrollConfig } from './scroll.config'
import { createAnimation } from './animation.gsap'

export default function Scene() {
  return <SceneStage scroll={scrollConfig} animation={createAnimation} />
}
