// PHASE00 · Master workstation: the Blender-rendered workstation, full screen.
import SceneStage from '../../core/rendering/SceneStage'
import InteractionLayer from '../../core/rendering/InteractionLayer'
import { SceneProvider } from '../../core/rendering/SceneContext'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import { workstationConfig, workstationScroll, workstationStillScroll } from './workstation.config'
import { createWorkstationAnimation } from './workstation.gsap'
import BackToDesk from './BackToDesk'
import DeskZoom from './DeskZoom'
import './workstation.css'

export default function MasterWorkstation() {
  const { reducedMotion } = useDeviceProfile()
  return (
    <SceneProvider config={workstationConfig}>
      <section id={workstationConfig.anchorId} className="mp-workstation" data-scene-id="PHASE00" aria-label="MindPROS master workstation">
        <SceneStage scroll={reducedMotion ? workstationStillScroll : workstationScroll} animation={createWorkstationAnimation} />
        <InteractionLayer pathwayIds={[]} />
        <DeskZoom />
        <BackToDesk />
      </section>
    </SceneProvider>
  )
}
