// LCG07 · one pinned stage for the group: the rendered film, the text of every
// scene over it, and the controls. Each scene brings { id, name, Overlay } (its
// text). The empty track below the stage gives every scene its scroll length.
// Reduced motion: the same text in normal page flow, each with one picture.
import { useCallback, useEffect, useRef, useState } from 'react'
import { getGSAP } from '../../core/animation/GSAPController'
import { setActive, setProgress } from '../../core/scrolling/ScrollManager'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import { onStory, runClock, SCENES, VH_PER_SECOND } from './story/clock'
import Film from './Film'
import { stillOf } from './story/film'
import { asked, worldReady } from './story/ready'
import Controls from './ui/Controls'
import { StillContext } from './ui/still'
import { blackAt, flashAt } from './world/director'
import styles from './stage.module.css'

// What each scene is about, in one picture (story seconds), for pages without motion.
const PICTURES = { TR_LCG06_to_LCG07: 2, 'P05-C01': 14, 'P05-C02': 31, 'P05-C03': 52.5, 'P05-C04': 72, TR_LCG07_to_LCG08: 84.5 }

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
  const { reducedMotion: still, mobile } = useDeviceProfile()
  const [near, setNear] = useState(false) // close enough to load pictures; far away they are released
  const [seen, setSeen] = useState(false) // on screen: run the clock
  const [ready, setReady] = useState(false)
  const root = useRef(null)
  const flash = useRef(null)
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

  // The desk asks for the film as soon as its monitor is clicked.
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

  if (still) {
    return (
      <StillContext value>
        <div className={styles.still}>
          {scenes.map(({ id, name, Overlay }) => (
            <section key={id} id={id} aria-label={name}>
              <img className={styles.photo} src={stillOf(PICTURES[id])} width="1280" height="720" alt="" loading="lazy" />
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
        <img className={styles.poster} src={stillOf(0)} alt="" loading="lazy" />
        <div className={styles.world} data-ready={ready} aria-hidden="true">
          {(near || seen) && <Film phone={mobile} onReady={onReady} />}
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
