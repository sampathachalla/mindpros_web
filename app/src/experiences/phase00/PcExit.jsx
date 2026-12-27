// PHASE00 · The PC is complete. Closing text, then the
// camera goes back out through the window and across the desk to the Codex
// Micro, where the capabilities start.
import { createPortal } from 'react-dom'
import { sceneReveal } from '../../core/animation/TextMotion'
import SceneStage from '../../core/rendering/SceneStage'
import { SceneProvider } from '../../core/rendering/SceneContext'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import { useSceneText } from '../../hooks/cinematic/useSceneText'
import DeskScreens from './DeskScreens'
import { exitConfig, forPhone, pinned, still } from './pcScenes.config'
import styles from './pcScenes.module.css'

const LIVE = ['pc'] // the PC's own screen, once the camera is outside again
const LEAVE = 0.27 // the camera starts to move out shortly after

function createText({ gsap, scope }) {
  const q = gsap.utils.selector(scope)
  return gsap.timeline({
    paused: true,
    data: sceneReveal(scope, { from: 0.04, to: LEAVE + 0.05, rest: ['[data-late]'] }),
    defaults: { ease: 'power2.out' },
  })
    .fromTo(scope, { '--shade': 0 }, { '--shade': 1, duration: 0.05, ease: 'none' }, 0.02)
    .fromTo(q('[data-closing]'), { visibility: 'hidden' }, { visibility: 'visible', duration: 0.01 }, 0.03)
    .to(q('[data-closing]'), { opacity: 0, duration: 0.05, ease: 'none' }, LEAVE)
    .to(scope, { '--shade': 0, duration: 0.05, ease: 'none' }, LEAVE)
    .set(q('[data-closing]'), { visibility: 'hidden' }, LEAVE + 0.05)
    .fromTo(q('[data-label]'), { opacity: 0 }, { opacity: 1, duration: 0.04 }, 0.95)
    .set({}, {}, 1)
}

function Overlay() {
  const { ref, visible, stageEl } = useSceneText(createText)
  if (!visible) return null
  return createPortal(
    <div ref={ref} className={styles.overlay}>
      <div className={styles.shade} />
      <div className={styles.copy} data-closing>
        <h2 className={styles.headline}>
          {['Connected in delivery.', 'Accountable through operation.'].map((line) => (
            <span key={line} className={styles.mask}><span data-line>{line}</span></span>
          ))}
        </h2>
        <p className={styles.lead} data-late>Explore the capabilities that bring this system to life.</p>
      </div>
      <p className={styles.section} data-label>CAPABILITIES</p>
    </div>,
    stageEl,
  )
}

export default function PcExit() {
  const { mobile, reducedMotion } = useDeviceProfile()
  return (
    <SceneProvider config={mobile ? forPhone(exitConfig) : exitConfig}>
      <section id={exitConfig.anchorId} className={styles.root} aria-label={exitConfig.name}>
        <SceneStage scroll={reducedMotion ? still : pinned} />
        <DeskScreens ids={LIVE} fadeIn={10} />
        <Overlay />
      </section>
    </SceneProvider>
  )
}
