// LCG09 · one pinned stage for the group: the rendered film, the text of every
// scene over it, the buttons on the keys, and the controls. Each scene brings
// { id, name, Overlay }. The empty track below the stage gives every scene its
// scroll length. Reduced motion: the same text and the form in normal page flow,
// each with one picture of its scene.
import { useCallback, useEffect, useRef, useState } from 'react'
import { getGSAP } from '../../core/animation/GSAPController'
import { setActive, setProgress } from '../../core/scrolling/ScrollManager'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import Film from './Film'
import { onStory, runClock, sceneLength, SCENES, ss } from './story/clock'
import { stillOf } from './story/film'
import Controls from './ui/Controls'
import Keys from './ui/Keys'
import { StillContext } from './ui/still'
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

export default function ConnectivityStage({ scenes }) {
  const { reducedMotion: still, mobile } = useDeviceProfile()
  const [near, setNear] = useState(false) // close enough to load pictures; far away they are released
  const [seen, setSeen] = useState(false) // on screen: run the clock
  const [ready, setReady] = useState(false)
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

  // The first picture comes out of the dark.
  useEffect(() => {
    if (still) return undefined
    return onStory((T) => { black.current.style.opacity = 1 - ss(0, 0.5, T) })
  }, [still])

  const onReady = useCallback(() => setReady(true), [])

  if (still) {
    return (
      <StillContext value>
        <div className={styles.still}>
          {scenes.filter(({ Overlay }) => Overlay).map(({ id, name, picture, Overlay }) => (
            <section key={id} id={id} aria-label={name}>
              <img className={styles.photo} src={stillOf(picture)} width="1280" height="720" alt="" loading="lazy" />
              <Overlay />
            </section>
          ))}
        </div>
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
        {scenes.map(({ id, name, Overlay }) => Overlay && <section key={id} className={styles.scene} data-story-text aria-label={name}><Overlay /></section>)}
        <Keys />
        <Controls />
      </div>
      <div className={styles.track}>
        {scenes.map(({ id }) => <Track key={id} id={id} />)}
        <div className={styles.end} />
      </div>
    </div>
  )
}
