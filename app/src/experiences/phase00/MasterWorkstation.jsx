// PHASE00 · Master workstation: the Blender-rendered workstation, full screen.
import SceneStage from '../../core/rendering/SceneStage'
import InteractionLayer from '../../core/rendering/InteractionLayer'
import { SceneProvider } from '../../core/rendering/SceneContext'
import { workstationConfig, workstationScroll } from './workstation.config'
import { createWorkstationAnimation } from './workstation.gsap'
import './workstation.css'

export default function MasterWorkstation() {
  return (
    <SceneProvider config={workstationConfig}>
      <section id={workstationConfig.anchorId} className="mp-workstation" data-scene-id="PHASE00" aria-label="MindPROS master workstation">
        <SceneStage scroll={workstationScroll} animation={createWorkstationAnimation} />
        <InteractionLayer pathwayIds={[]} />
      </section>
    </SceneProvider>
  )
}
