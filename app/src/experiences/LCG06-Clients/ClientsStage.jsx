// LCG06 · one pinned stage for the group: the rendered film, the live logos on
// its tiles and the text of every scene. The empty track below the stage gives
// every scene its scroll length. Reduced motion: the same text and logos in
// normal page flow, each scene with one picture.
import { useCallback, useEffect, useRef, useState } from 'react'
import { getGSAP } from '../../core/animation/GSAPController'
import { setActive, setProgress } from '../../core/scrolling/ScrollManager'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import Film from './Film'
import { onStory, runClock, sceneLength, SCENES, ss, story } from './story/clock'
import AllClients from './ui/AllClients'
import Tiles from './ui/Tiles'
import styles from './stage.module.css'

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

export default function ClientsStage({ scenes }) {
  const { reducedMotion: still, mobile } = useDeviceProfile()
  const [near, setNear] = useState(false) // close enough to load pictures; far away they are released
  const [seen, setSeen] = useState(false) // on screen: run the clock
  const [ready, setReady] = useState(false)
  const [all, setAll] = useState(false) // "View All Clients" is open
  const root = useRef(null)
  const black = useRef(null)

  useEffect(() => {
    if (still) return undefined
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

  // The last picture goes dark.
  useEffect(() => {
    if (still) return undefined
    return onStory((T) => { black.current.style.opacity = ss(story.dur - 0.35, story.dur, T) })
  }, [still])

  const onReady = useCallback(() => setReady(true), [])
  const openAll = useCallback(() => setAll(true), [])
  const closeAll = useCallback(() => setAll(false), [])

  if (still) {
    return (
      <div className={styles.still}>
        {scenes.filter(({ Still }) => Still).map(({ id, name, Still }) => <section key={id} id={id} aria-label={name}><Still /></section>)}
      </div>
    )
  }

  return (
    <div ref={root} className={styles.root}>
      <div className={styles.stage}>
        <div className={styles.world} data-ready={ready} aria-hidden="true">
          {(near || seen) && <Film phone={mobile} onReady={onReady} />}
          {(near || seen) && <Tiles />}
        </div>
        {scenes.filter(({ Overlay }) => Overlay).map(({ id, name, Overlay }) => <section key={id} className={styles.scene} data-story-text aria-label={name}><Overlay onAll={openAll} /></section>)}
        <div ref={black} className={styles.black} />
        <AllClients open={all} onClose={closeAll} />
      </div>
      <div className={styles.track}>
        {scenes.map(({ id }) => <Track key={id} id={id} />)}
        <div className={styles.end} />
      </div>
    </div>
  )
}
