// LCG03 + LCG04 · one pinned stage for both groups, because they share the
// clock: the rendered film, the text of every component over it, and the
// controls. Each component brings { id, name, Overlay }. The empty track below
// the stage gives every component its scroll length. Reduced motion: the same
// text in normal page flow, each with one picture of its shot.
import { useCallback, useEffect, useRef, useState } from 'react'
import { getGSAP } from '../../core/animation/GSAPController'
import { setActive, setProgress } from '../../core/scrolling/ScrollManager'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import Film from './Film'
import { onStory, runClock, sceneLength, SCENES, ss, story, veilAt } from './story/clock'
import Back from './ui/Back'
import Controls from './ui/Controls'
import Overview from './ui/Overview'
import { StillContext } from './ui/still'
import { visit } from './ui/travel'
import styles from './stage.module.css'

const POSTER = `${import.meta.env.BASE_URL}cinematic/phase00/pc-exit/v001/`

function Track({ id }) {
  const ref = useRef(null)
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
  return <div ref={ref} id={id} data-scene-id={id} style={{ height: `${sceneLength(SCENES.find((s) => s.id === id))}vh` }} />
}

// groups: [{ id, anchor, name, land, scenes }]. `anchor` is the id the site menu goes to, `land` its story time in the group.
export default function InteriorStage({ groups, next }) {
  const { reducedMotion, mobile } = useDeviceProfile()
  const [near, setNear] = useState(false) // close enough to load pictures; far away they are released
  const [seen, setSeen] = useState(false) // on screen: run the clock
  const [ready, setReady] = useState(false)
  const root = useRef(null)
  const poster = useRef(null)
  const black = useRef(null)
  const still = reducedMotion
  const scenes = groups.flatMap((group) => group.scenes)

  useEffect(() => {
    if (still) {
      // The layer around this stage (Follow) shows it once its first scene has begun.
      setProgress(SCENES[0].id, 1, 1)
      return undefined
    }
    const load = new IntersectionObserver(([e]) => {
      setNear(e.isIntersecting)
      if (!e.isIntersecting) setReady(false)
    }, { rootMargin: '200% 0px' })
    const show = new IntersectionObserver(([e]) => setSeen(e.isIntersecting), { rootMargin: '5% 0px' })
    load.observe(root.current)
    show.observe(root.current)
    return () => {
      load.disconnect()
      show.disconnect()
    }
  }, [still])

  useEffect(() => (still || !seen ? undefined : runClock()), [still, seen])

  // The first picture is the last one of PC-EXIT; it stays until the film is drawn.
  useEffect(() => {
    if (still) return undefined
    return onStory((T) => {
      poster.current.style.opacity = T > 9 ? 0 : ready ? 1 - ss(0.05, 0.9, T) : 1
      black.current.style.opacity = Math.max(veilAt(T), ss(story.dur - 1.3, story.dur - 0.1, T))
    })
  }, [still, ready])

  // LCG05 asks for the AI use cases and says where to come back to.
  useEffect(() => {
    const open = ({ detail }) => visit('TR_P04-C05_to_P11', Number.isFinite(detail?.returnScrollY) ? detail.returnScrollY : undefined)
    window.addEventListener('mindpros:ai-use-case', open)
    return () => window.removeEventListener('mindpros:ai-use-case', open)
  }, [])

  const onReady = useCallback(() => setReady(true), [])
  const onSkip = () => document.querySelector(next)?.scrollIntoView({ behavior: 'instant' })

  if (still) {
    return (
      <StillContext value>
        {groups.map(({ id, anchor, name, scenes: own }) => (
          <div key={id} id={anchor} data-lcg-id={id} role="region" aria-label={name} className={styles.still}>
            {own.filter(({ Overlay }) => Overlay).map(({ id: scene, name: title, Overlay }) => <section key={scene} id={scene} aria-label={title}><Overlay /></section>)}
          </div>
        ))}
      </StillContext>
    )
  }

  return (
    <div ref={root} className={styles.root}>
      <div className={styles.stage}>
        <div className={styles.world} data-ready={ready} aria-hidden="true">
          {(near || seen) && <Film phone={mobile} onReady={onReady} />}
        </div>
        <div ref={black} className={styles.black} />
        <img ref={poster} className={styles.poster} data-phone={mobile} src={`${POSTER}${mobile ? 'mobile' : 'desktop'}/frames/frame_0154.webp`} alt="" loading="lazy" />
        {scenes.map(({ id, name, Overlay }) => Overlay && <section key={id} className={styles.scene} aria-label={name}><Overlay /></section>)}
        <Overview />
        <Controls onSkip={onSkip} />
      </div>
      <div className={styles.track}>
        {groups.map(({ id, anchor, land, scenes: own }) => (
          <div key={id} data-lcg-id={id} className={styles.group}>
            <div id={anchor} className={styles.marker} style={{ top: `${sceneLength({ from: 0, to: land })}vh` }} />
            {own.map((scene) => <Track key={scene.id} id={scene.id} />)}
          </div>
        ))}
        <div className={styles.end} />
      </div>
      <Back onStage={seen} />
    </div>
  )
}
