// PHASE00 · PC overview. The camera rests inside the PC: text on the left, the
// topics at the top (PcNav.jsx). Pointing at a topic lights the dot on its part.
// A topic or a part goes straight to its chapter; going
// on scrolling moves the camera to the pump, where the Hero starts.
import { useState } from 'react'
import { createPortal } from 'react-dom'
import IdleLoop from '../../core/rendering/IdleLoop'
import SceneStage from '../../core/rendering/SceneStage'
import { SceneProvider, useScene } from '../../core/rendering/SceneContext'
import { projectAnchor } from '../../core/responsive/ViewportManager'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import { useSceneText } from '../../hooks/cinematic/useSceneText'
import { overviewReveal, takeText, useArriving } from './arrival'
import DeskScreens from './DeskScreens'
import { jumpTo } from './jump'
import PcNav from './PcNav'
import PcOverviewText from './PcOverviewText'
import { CHAPTERS, forPhone, overviewConfig, PARTS, pinned, still, topicOf } from './pcScenes.config'
import styles from './pcScenes.module.css'

const LIVE = ['pc'] // the PC's own screen, at the edge of the picture
const HOLD = { from: 0.03, to: 0.5 } // the camera rests until here
const SCROLL = { ...pinned, distance: '400vh' } // longer than the pictures need: time to read

function createText({ gsap, scope }) {
  // After the zoom the text goes on where it was, and the dots fade in.
  const carry = () => {
    const text = takeText()
    scope.toggleAttribute('data-arrived', Boolean(text))
    return text
  }
  return gsap.timeline({
    paused: true,
    data: overviewReveal(scope, { from: 0.04, to: HOLD.to + 0.09, carry }),
    defaults: { ease: 'power2.out' },
  })
    .fromTo(scope, { '--shade': 0, visibility: 'hidden' }, { '--shade': 1, visibility: 'visible', duration: 0.08, ease: 'none' }, HOLD.from)
    .to(scope, { opacity: 0, '--shade': 0, duration: 0.09, ease: 'none' }, HOLD.to)
    .set(scope, { visibility: 'hidden' }, HOLD.to + 0.09)
    // The empty call keeps the timeline exactly one unit long.
    .set({}, {}, 1)
}

const WIDE = window.matchMedia('(min-width: 1280px)') // as in pcNav.module.css: the topics stand at the top

function Overlay({ lit, onLit, onMenu }) {
  const { ref, visible, stageEl } = useSceneText(createText)
  const { layout } = useScene()
  const { mobile } = useDeviceProfile()
  const [open, setOpen] = useState(null) // 'all', or the part whose chapters are listed
  if (!visible) return null
  const listed = CHAPTERS.filter(({ part }) => open === 'all' || part === open)
  const choose = (id) => {
    const own = CHAPTERS.filter(({ part }) => part === id)
    if (own.length === 1) jumpTo(own[0].scene)
    else if (WIDE.matches) onMenu(true)
    else setOpen(open === id ? null : id)
  }
  return createPortal(
    <div ref={ref} className={styles.overlay} data-story-text>
      <div className={styles.shade} />
      <PcOverviewText open={open} onToggle={() => setOpen(open === 'all' ? null : 'all')}>
        <ul id="pc-chapters" className={styles.chapters} data-open={open !== null}>
          {listed.map(({ scene, label }) => (
            <li key={scene}><button type="button" className={styles.chapter} onClick={() => jumpTo(scene)}>{label}</button></li>
          ))}
        </ul>
      </PcOverviewText>
      {layout && PARTS.map(({ id, name, ...at }) => (
        <button
          key={id}
          type="button"
          className={styles.marker}
          style={projectAnchor(...at[mobile ? 'mobile' : 'desktop'], layout.rect)}
          data-marker
          data-lit={lit === id}
          onPointerEnter={() => onLit(id)}
          onPointerLeave={() => onLit(null)}
          onFocus={() => onLit(id)}
          onBlur={() => onLit(null)}
          aria-label={`${name}: ${CHAPTERS.filter(({ part }) => part === id).map(({ label }) => label).join(', ')}`}
          onClick={() => choose(id)}
        >
          <span className={styles.name} aria-hidden="true">{topicOf(id)}</span>
        </button>
      ))}
    </div>,
    stageEl,
  )
}

export default function PcOverview() {
  const { mobile, reducedMotion } = useDeviceProfile()
  const [lit, setLit] = useState(null) // the part whose topic is pointed at, or the part itself
  const arriving = useArriving()
  const [menu, setMenu] = useState(false) // the three topics of "Who we are"
  return (
    <SceneProvider config={mobile ? forPhone(overviewConfig) : overviewConfig}>
      <section id={overviewConfig.anchorId} className={styles.root} aria-label={overviewConfig.name}>
        <SceneStage scroll={reducedMotion ? still : SCROLL} />
        <IdleLoop until={0.5} />
        <DeskScreens ids={LIVE} awake={arriving} />
        <Overlay lit={lit} onLit={setLit} onMenu={setMenu} />
        <PcNav arriving={arriving} lit={lit} onLit={setLit} menu={menu} onMenu={setMenu} />
      </section>
    </SceneProvider>
  )
}
