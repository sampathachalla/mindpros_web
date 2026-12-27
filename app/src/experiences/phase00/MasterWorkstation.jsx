// PHASE00 · Master workstation: the Blender-rendered workstation, full screen.
import { useRef } from 'react'
import SceneStage from '../../core/rendering/SceneStage'
import IdleLoop from '../../core/rendering/IdleLoop'
import InteractionLayer from '../../core/rendering/InteractionLayer'
import { SceneProvider } from '../../core/rendering/SceneContext'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import { workstationConfig, workstationPhoneConfig, workstationScroll, workstationStillScroll } from './workstation.config'
import { createWorkstationAnimation } from './workstation.gsap'
import BackToDesk from './BackToDesk'
import DeskZoom from './DeskZoom'
import ScrollRing from './ScrollRing'
import SectionNav from './SectionNav'
import './workstation.css'

export default function MasterWorkstation() {
  const { mobile, reducedMotion } = useDeviceProfile()
  const leaveRef = useRef(null) // DeskZoom's way back from a section to the desk
  return (
    <SceneProvider config={mobile ? workstationPhoneConfig : workstationConfig}>
      <section id={workstationConfig.anchorId} className="mp-workstation" data-scene-id="PHASE00" aria-label="MindPROS master workstation">
        <SceneStage scroll={reducedMotion ? workstationStillScroll : workstationScroll} animation={createWorkstationAnimation} />
        <IdleLoop until={0.004} />
        <InteractionLayer pathwayIds={[]} />
        <DeskZoom leaveRef={leaveRef} />
        <BackToDesk leaveRef={leaveRef} />
        <SectionNav />
        <ScrollRing />
      </section>
    </SceneProvider>
  )
}
