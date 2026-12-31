// BUILD · One film with its texts. The stage stays on screen while the scene scrolls by
// (position: sticky); the scroll moves the film, and each text comes once its part is
// moving into place. A panel (children) comes after the film and rises over its last picture. Films follow each other through black, so no edge slides past.
// Reduced motion: a still picture with all the texts under it.
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { getGSAP } from '../../core/animation/GSAPController'
import { textMotion } from '../../core/animation/TextMotion'
import { releaseScene } from '../../core/navigation/SceneManager'
import CinematicRenderer from '../../core/rendering/CinematicRenderer'
import { loadStart, targetFrameFor } from '../../core/rendering/FrameSequencePlayer'
import { pickVariant } from '../../core/responsive/DeviceProfile'
import { clamp01, getScrollState, onProgress, setProgress } from '../../core/scrolling/ScrollManager'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import { loadManifest } from '../../services/manifestService'
import { KINDS } from './BuildText'
import { OPENING, paceOf, placeOf, RETURN, SCENES, screensOf } from './story'
import styles from './build.module.css'

const TEMPO = 2 // text times (TextMotion.js) for each screen of scroll
const FADE = 0.2 // screens of scroll in which a film goes to black, or comes out of it
const OPEN = 0.8 // screens in which the container comes in
const CLOSE = 0.4 // screens in which its film goes over into the desk's
const BLEND = 0.6 // screens in which the film before it dissolves into a film
const FINE = 10001 // steps in which the place in the film is read
const ENTER = 0.15 // screens into a scene before its first step counts, so its first part is seen coming
const NO_LIGHTS = []
const FIRST = -1 // before the start: this text is there when the page opens

const pictureAt = (variant, share) => {
  const picture = String(Math.round(share * (variant.count - 1))).padStart(4, '0')
  return `${variant.baseUrl}${variant.pattern.replace('{index:04}', picture)}`
}

// The last picture of the film before a scene that 'blends', at the place that film had on the page.
function useBefore(scene) {
  const before = scene.blends ? SCENES[SCENES.indexOf(scene) - 1] : null
  const [src, setSrc] = useState(null)
  useEffect(() => {
    if (!before) return undefined
    let gone = false
    loadManifest(before.dir)
      .then((manifest) => { if (!gone) setSrc(pictureAt(pickVariant(manifest), before.steps.at(-1)[1])) })
      .catch((error) => console.warn(`${scene.id}: no picture to blend from.`, error))
    return () => { gone = true }
  }, [scene, before])
  return src && { src, middle: before.middle }
}

// The desk behind the container: the picture on which the opening stops, or the one on which the desk goes on.
function useDesk(inside, closes) {
  const [src, setSrc] = useState(null)
  useEffect(() => {
    if (!inside) return undefined
    let gone = false
    loadManifest(closes ? RETURN.dir : OPENING.dir)
      .then((manifest) => { if (!gone) setSrc(pictureAt(pickVariant(manifest), closes ? RETURN.start : OPENING.steps.at(-1)[1])) })
      .catch((error) => console.warn('No desk behind the container.', error))
    return () => { gone = true }
  }, [inside, closes])
  return src
}

// The scene's own film: its range and pace, and its own still.
function useFilm(scene) {
  const [manifest, setManifest] = useState(null)
  useEffect(() => {
    let gone = false
    loadManifest(scene.dir)
      .then((loaded) => { if (!gone) setManifest(loaded) })
      .catch((error) => console.warn(`${scene.id}: no film.`, error))
    return () => { gone = true }
  }, [scene])
  return useMemo(() => {
    if (!manifest) return null
    const pace = paceOf(scene)
    const own = (variant) => {
      if (!variant) return variant
      const frameUrl = (share) => pictureAt(variant, share)
      return { ...variant, pace, video: scene.pictures ? null : variant.video, poster: scene.continues ? frameUrl(scene.start) : null, still: frameUrl(scene.still) }
    }
    return { ...manifest, poster: null, desktop: own(manifest.desktop), mobile: own(manifest.mobile) }
  }, [manifest, scene])
}

export default function BuildScene({ scene, first = false, children }) {
  const { id, name, blocks, lights = NO_LIGHTS, rises = false, covered = false, continues = false, middle, slides = false, inside = false, opens = false, closes = false } = scene
  const { mobile, reducedMotion } = useDeviceProfile()
  const film = useFilm(scene)
  const before = useBefore(scene)
  const desk = useDesk(inside, closes)
  const under = useRef(null)
  const section = useRef(null)
  const stage = useRef(null)
  const way = useRef(null)
  const dark = useRef(null)
  const picture = useRef(null)
  const texts = useRef([])
  const [near, setNear] = useState(first)
  const [now, setNow] = useState({ step: 0, lit: 0 })
  const screens = screensOf(scene)

  // A film is loaded one screen before it is needed, and its pictures are dropped when it is far away.
  useEffect(() => {
    const watcher = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        setNear(true)
        const { progress, direction } = getScrollState(id)
        setProgress(id, progress, direction) // asks for the pictures again
      } else releaseScene(id)
    }, { rootMargin: '100% 0px' })
    watcher.observe(section.current)
    return () => watcher.disconnect()
  }, [id])

  // The start of its video is downloaded earlier still, while the scene is below the screen.
  useEffect(() => {
    if (!film || first || reducedMotion) return undefined
    const watcher = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return
      watcher.disconnect()
      if (entry.boundingClientRect.top > 0) loadStart(pickVariant(film))
    }, { rootMargin: '0px 0px 300% 0px' })
    watcher.observe(section.current)
    return () => watcher.disconnect()
  }, [film, first, reducedMotion])

  useLayoutEffect(() => {
    if (reducedMotion) return undefined
    const { ScrollTrigger } = getGSAP()
    const pace = paceOf(scene)
    const stops = scene.steps.map((_, i) => scene.steps.slice(0, i + 1).reduce((sum, [length]) => sum + length, 0))
    const motions = blocks.map((block, i) => {
      const { from, to } = placeOf(scene, block)
      const [root, shade] = [texts.current[i], texts.current[i].previousElementSibling]
      return textMotion(root, first && block.step === 0 ? FIRST : from * TEMPO, to * TEMPO, shade)
    })

    const show = (p) => {
      const at = p * screens
      motions.forEach((motion) => motion?.update(at * TEMPO))
      const opening = first || rises || continues ? 1 : clamp01(at / FADE)
      const leaving = covered ? 1 : clamp01((screens - at) / FADE)
      if (inside) {
        const open = Math.min(opens ? clamp01(at / OPEN) : 1, closes ? clamp01((screens - at) / CLOSE) : 1)
        stage.current.style.setProperty('--open', open * open * (3 - 2 * open))
      }
      dark.current.style.opacity = inside ? 0 : 1 - Math.min(opening, leaving)
      if (under.current) under.current.style.opacity = 1 - clamp01(at / BLEND)
      const share = targetFrameFor(p, FINE, pace) / (FINE - 1)
      if (slides) picture.current.style.setProperty('--moved', clamp01(share / 0.6) ** 2 * (3 - 2 * clamp01(share / 0.6)))
      const step = !first && at < ENTER ? -1 : Math.max(0, stops.findIndex((end) => at <= end + 0.001))
      const lit = lights.filter((light) => share >= light).length
      setNow((old) => (old.step === step && old.lit === lit ? old : { step, lit }))
    }
    // Lying over the end of the film before it, a scene shows only from its own start on.
    const live = (on) => stage.current.toggleAttribute('data-waiting', !on && !first && !rises)

    const trigger = ScrollTrigger.create({
      id: `scene:${id}`,
      trigger: section.current,
      start: 'top top',
      end: () => `+=${way.current.offsetHeight}`,
      invalidateOnRefresh: true,
      onUpdate: (self) => setProgress(id, self.progress, self.direction),
      onEnter: () => live(true),
      onLeaveBack: () => live(false),
      onRefresh: (self) => {
        live(self.scroll() >= self.start)
        setProgress(id, self.progress, self.direction)
      },
    })
    live(trigger.scroll() >= trigger.start)
    show(trigger.progress)
    const off = onProgress(id, show)
    return () => {
      off()
      trigger.kill()
      motions.forEach((motion) => motion?.revert())
    }
  }, [scene, id, blocks, lights, screens, first, rises, covered, continues, slides, inside, opens, closes, reducedMotion, mobile])

  return (
    <section
      ref={section}
      id={id}
      aria-label={name}
      className={styles.scene}
      data-still={reducedMotion}
      data-over={!first && !rises}
      data-look={scene.look}
      data-inside={inside}
      data-closes={closes}
    >
      <div ref={stage} className={styles.stage}>
        {desk && !reducedMotion && <img src={desk} alt="" className={styles.desk} />}
        {inside && !reducedMotion && <div className={styles.container} />}
        <div ref={picture} className={styles.film} data-middle={Boolean(middle)} style={middle && { '--at': middle[0], '--size': middle[1] }}>
          {near && film && (
            <CinematicRenderer
              sceneId={id}
              manifest={film}
              label={name}
              alt={film.alt}
              fit="cover"
              focal={{ x: mobile ? 0.5 : scene.focal ?? 0.8, y: 0.5 }}
            />
          )}
        </div>
        {near && before && !reducedMotion && (
          <div ref={under} className={styles.film} data-middle style={{ '--at': before.middle[0], '--size': before.middle[1], opacity: 0 }}>
            <img src={before.src} alt="" className={styles.before} />
          </div>
        )}
        <div ref={dark} className={styles.dark} />
        {blocks.map((block, i) => {
          const Text = KINDS[block.kind]
          return (
            <div key={i} className={styles.layer} data-story-text>
              <div className={block.kind === 'hero' ? styles.shadeHero : styles.shade} />
              <div ref={(el) => { texts.current[i] = el }} className={block.kind === 'hero' ? styles.heroText : styles.text}>
                <Text {...block} from={block.step} step={reducedMotion ? Infinity : now.step} lit={reducedMotion ? Infinity : now.lit} />
              </div>
            </div>
          )
        })}
      </div>
      <div ref={way} className={styles.way} style={{ '--screens': screens }} />
      {children}
    </section>
  )
}
