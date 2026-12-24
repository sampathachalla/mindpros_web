// PHASE00 · PC overview. The camera rests inside the PC: text on the left, a
// marker on each part. A part or a button goes straight to its chapter; going
// on scrolling moves the camera to the pump, where the Hero starts.
import { useState } from 'react'
import { createPortal } from 'react-dom'
import IdleLoop from '../../core/rendering/IdleLoop'
import SceneStage from '../../core/rendering/SceneStage'
import { SceneProvider, useScene } from '../../core/rendering/SceneContext'
import { projectAnchor } from '../../core/responsive/ViewportManager'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import { useSceneText } from '../../hooks/cinematic/useSceneText'
import { jumpTo } from './jump'
import { CHAPTERS, forPhone, overviewConfig, PARTS, pinned, still } from './pcScenes.config'
import styles from './pcScenes.module.css'

const HOLD = { from: 0.03, to: 0.5 } // the camera rests until here

function createText({ gsap, scope }) {
  const q = gsap.utils.selector(scope)
  return gsap.timeline({ paused: true, defaults: { ease: 'power2.out' } })
    .fromTo(scope, { '--shade': 0, visibility: 'hidden' }, { '--shade': 1, visibility: 'visible', duration: 0.08, ease: 'none' }, HOLD.from)
    .fromTo(q('[data-eyebrow]'), { opacity: 0 }, { opacity: 1, duration: 0.05 }, 0.06)
    .fromTo(q('[data-line]'), { yPercent: 110 }, { yPercent: 0, duration: 0.07, stagger: 0.03, ease: 'power3.out' }, 0.08)
    .fromTo(q('[data-late]'), { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.05, stagger: 0.03 }, 0.16)
    .fromTo(q('[data-marker]'), { opacity: 0 }, { opacity: 1, duration: 0.04, stagger: 0.012 }, 0.2)
    .to(scope, { opacity: 0, '--shade': 0, duration: 0.09, ease: 'none' }, HOLD.to)
    .set(scope, { visibility: 'hidden' }, HOLD.to + 0.09)
    // The empty call keeps the timeline exactly one unit long.
    .set({}, {}, 1)
}

function Overlay() {
  const { ref, visible, stageEl } = useSceneText(createText)
  const { layout } = useScene()
  const { mobile } = useDeviceProfile()
  const [open, setOpen] = useState(null) // 'all', or the part whose chapters are listed
  if (!visible) return null
  const listed = CHAPTERS.filter(({ part }) => open === 'all' || part === open)
  const choose = (id) => {
    const own = CHAPTERS.filter(({ part }) => part === id)
    if (own.length === 1) jumpTo(own[0].scene)
    else setOpen(open === id ? null : id)
  }
  return createPortal(
    <div ref={ref} className={styles.overlay}>
      <div className={styles.shade} />
      <div className={styles.copy} data-open={open !== null}>
        <p className={styles.eyebrow} data-eyebrow>INSIDE MINDPROS</p>
        <h2 className={styles.headline}>
          {['Explore MindPROS', 'from within.'].map((line) => (
            <span key={line} className={styles.mask}><span data-line>{line}</span></span>
          ))}
        </h2>
        <p className={styles.lead} data-late>Follow the story or select a component to explore how we work.</p>
        <button type="button" className={styles.toggle} data-late aria-expanded={open === 'all'} aria-controls="pc-chapters" onClick={() => setOpen(open === 'all' ? null : 'all')}>
          Explore all 8 <span aria-hidden="true">{open === 'all' ? '−' : '+'}</span>
        </button>
        <ul id="pc-chapters" className={styles.chapters} data-open={open !== null}>
          {listed.map(({ scene, label }) => (
            <li key={scene}><button type="button" className={styles.chapter} onClick={() => jumpTo(scene)}>{label}</button></li>
          ))}
        </ul>
      </div>
      {layout && PARTS.map(({ id, name, ...at }) => (
        <button
          key={id}
          type="button"
          className={styles.marker}
          style={projectAnchor(...at[mobile ? 'mobile' : 'desktop'], layout.rect)}
          data-marker
          aria-label={`${name}: ${CHAPTERS.filter(({ part }) => part === id).map(({ label }) => label).join(', ')}`}
          onClick={() => choose(id)}
        >
          <span className={styles.name} aria-hidden="true">{CHAPTERS.filter(({ part }) => part === id).length > 1 ? 'Who we are' : CHAPTERS.find(({ part }) => part === id).label}</span>
        </button>
      ))}
    </div>,
    stageEl,
  )
}

export default function PcOverview() {
  const { mobile, reducedMotion } = useDeviceProfile()
  return (
    <SceneProvider config={mobile ? forPhone(overviewConfig) : overviewConfig}>
      <section id={overviewConfig.anchorId} className={styles.root} aria-label={overviewConfig.name}>
        <SceneStage scroll={reducedMotion ? still : pinned} />
        <IdleLoop until={0.5} />
        <Overlay />
      </section>
    </SceneProvider>
  )
}
