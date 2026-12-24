// LCG07 · one pinned stage for the group: the live world, the text of every
// scene over it, and the controls. Each scene brings { id, name, Overlay }
// (its text); the 3D parts are in each component's Scene.jsx and load with the
// world. The empty track below the stage gives every scene its scroll length. Reduced motion or no WebGL: the same text in
// normal page flow, without the world.
import { Component, lazy, Suspense, useCallback, useEffect, useRef, useState } from 'react'
import { getGSAP } from '../../core/animation/GSAPController'
import { setActive, setProgress } from '../../core/scrolling/ScrollManager'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import { onStory, runClock, SCENES, VH_PER_SECOND } from './story/clock'
import { asked, worldReady } from './story/ready'
import Controls from './ui/Controls'
import { StillContext } from './ui/still'
import { blackAt, flashAt } from './world/director'
import styles from './stage.module.css'

const World = lazy(() => import('./world/World'))
const POSTER = `${import.meta.env.BASE_URL}cinematic/LCG07/_group/v001/poster.webp`

class WorldBoundary extends Component {
  constructor(props) {
    super(props)
    this.state = { failed: false }
  }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  componentDidCatch(error) {
    console.error('LCG07 world:', error)
    this.props.onFail()
  }

  render() {
    return this.state.failed ? null : this.props.children
  }
}

const hasWebGL = () => {
  try {
    return Boolean(document.createElement('canvas').getContext('webgl2'))
  } catch {
    return false
  }
}

function Track({ id }) {
  const ref = useRef(null)
  const { from, to } = SCENES.find((s) => s.id === id)
  useEffect(() => {
    const { ScrollTrigger } = getGSAP()
    const trigger = ScrollTrigger.create({
      id: `scene:${id}`,
      trigger: ref.current,
      start: 'top top',
      end: 'bottom top',
      invalidateOnRefresh: true,
      onUpdate: (self) => setProgress(id, self.progress, self.direction),
      onRefresh: (self) => setProgress(id, self.progress, self.direction),
      onToggle: (self) => setActive(id, self.isActive),
    })
    ScrollTrigger.sort()
    ScrollTrigger.refresh()
    return () => {
      trigger.kill()
      setProgress(id, 0, 1)
    }
  }, [id])
  return <div ref={ref} id={id} data-scene-id={id} style={{ height: `${(to - from) * VH_PER_SECOND}vh` }} />
}

export default function GovernmentStage({ scenes }) {
  const { reducedMotion, mobile } = useDeviceProfile()
  const [failed, setFailed] = useState(() => !hasWebGL())
  const [near, setNear] = useState(false) // close enough to load the world
  const [seen, setSeen] = useState(false) // on screen: draw it
  const [ready, setReady] = useState(false)
  const root = useRef(null)
  const flash = useRef(null)
  const black = useRef(null)
  const still = reducedMotion || failed

  useEffect(() => {
    if (still) return undefined
    const load = new IntersectionObserver(([e]) => e.isIntersecting && setNear(true), { rootMargin: '200% 0px' })
    const show = new IntersectionObserver(([e]) => setSeen(e.isIntersecting), { rootMargin: '5% 0px' })
    load.observe(root.current)
    show.observe(root.current)
    return () => {
      load.disconnect()
      show.disconnect()
    }
  }, [still])

  // The desk asks for the world as soon as its monitor is clicked.
  useEffect(() => {
    if (still) worldReady() // nothing to wait for
    else asked.then(() => setNear(true))
  }, [still])

  useEffect(() => (still || !seen ? undefined : runClock()), [still, seen])

  useEffect(() => {
    if (still) return undefined
    return onStory((_, t) => {
      flash.current.style.opacity = flashAt(t)
      black.current.style.opacity = blackAt(t)
    })
  }, [still])

  const onReady = useCallback(() => {
    setReady(true)
    worldReady()
  }, [])
  const onFail = useCallback(() => setFailed(true), [])

  if (still) {
    return (
      <StillContext value>
        <div className={styles.still}>
          {scenes.map(({ id, name, Overlay }) => <section key={id} id={id} aria-label={name}><Overlay /></section>)}
        </div>
      </StillContext>
    )
  }

  return (
    <div ref={root} className={styles.root}>
      <div className={styles.stage}>
        <img className={styles.poster} src={POSTER} alt="" loading="lazy" />
        <div className={styles.world} data-ready={ready} aria-hidden="true">
          {(near || seen) && (
            <WorldBoundary onFail={onFail}>
              <Suspense fallback={null}>
                <World active={seen || !ready} light={mobile} onReady={onReady} />
              </Suspense>
            </WorldBoundary>
          )}
        </div>
        <div ref={flash} className={styles.flash} />
        <div ref={black} className={styles.black} />
        {scenes.map(({ id, name, Overlay }) => <section key={id} className={styles.scene} aria-label={name}><Overlay /></section>)}
        <Controls />
      </div>
      <div className={styles.track}>
        {scenes.map(({ id }) => <Track key={id} id={id} />)}
        <div className={styles.end} />
      </div>
    </div>
  )
}
