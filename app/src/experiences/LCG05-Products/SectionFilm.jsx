// LCG05 · a short rendered film inside a section (P04-C03, P04-C05). It plays
// once by itself as its place comes into the screen, and again after the
// visitor has scrolled back above it. It stands in a pool of the page's blue
// light on a floor line that draws out as it begins, with a faint reflection,
// so the devices sit on the page and not in front of it.
// Reduced motion shows its last picture. Each film is a scene of real devices
// (the showcase's laptop, phone, kiosk, rack, display), rendered on a
// transparent background so they stand straight on the page. Pictures from
// Blender: production LCG05 _Group/03_Assembly/Film/Scripts/film05c.py.
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import ScrollFilm from '../../core/rendering/ScrollFilm'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import styles from './sectionFilm.module.css'

// memory: the film's share of the page's picture memory; all eight can be near at once.
const FILMS = {
  sol: { width: 960, height: 600, total: 90, memory: 0.3 },
  net: { width: 960, height: 624, total: 120, memory: 0.35 },
  ai0: { width: 640, height: 400, total: 60, memory: 0.1 },
}
// film_v004 (film05d.py): the product films' light, one camera angle, blue floor lines.
const BASE = `${import.meta.env.BASE_URL}cinematic/LCG05/_group/film_v004/`
const START = 0.8 // the film begins once its top edge is above this share of the screen
const FPS = 30
const placeOf = (box) => ({ x: 0, y: 0, width: box.width, height: box.height })

export default function SectionFilm({ name, className = '' }) {
  const film = FILMS[name.slice(0, 3)]
  const { reducedMotion, mobile } = useDeviceProfile()
  const root = useRef(null)
  const shown = useRef(0)
  const [near, setNear] = useState(false) // close enough to load pictures; far away they are released
  const [ready, setReady] = useState(false)
  const [lit, setLit] = useState(reducedMotion) // the light and the floor line come in as the film begins
  const urlFor = useCallback((i) => `${BASE}${name}/f_${String(i).padStart(5, '0')}.webp`, [name])

  useEffect(() => {
    if (reducedMotion) return undefined
    const load = new IntersectionObserver(([entry]) => {
      setNear(entry.isIntersecting)
      if (!entry.isIntersecting) setReady(false)
    }, { rootMargin: '80% 0px' })
    load.observe(root.current)
    return () => load.disconnect()
  }, [reducedMotion])

  // Once its place is on screen the film plays on by the clock to its end and
  // rests there; below the screen again (scrolled back above it) it starts over.
  const frameAt = useMemo(() => (ms) => {
    const { top } = root.current.getBoundingClientRect()
    if (top > window.innerHeight) shown.current = 0
    else if (top < window.innerHeight * START) shown.current = Math.min(film.total - 1, shown.current + (Math.min(100, ms) / 1000) * FPS)
    const on = shown.current > 0
    setLit((was) => (was === on ? was : on))
    return shown.current
  }, [film])
  const onReady = useCallback(() => setReady(true), [])

  return (
    <div ref={root} className={`${styles.film} ${className}`} data-lit={lit || reducedMotion} style={{ aspectRatio: `${film.width} / ${film.height}` }} aria-hidden="true">
      <div className={styles.picture}>
        {/* The still steps aside once the film shows: both are see-through and would show twice. */}
        <img src={urlFor(reducedMotion ? film.total - 1 : 0)} width={film.width} height={film.height} alt="" loading="lazy" decoding="async" style={{ visibility: near && ready ? 'hidden' : 'visible' }} />
        {near && !reducedMotion && (
          <div className={styles.moving} data-ready={ready}>
            <ScrollFilm label={`LCG05 ${name}`} size={film} total={film.total} urlFor={urlFor} frameAt={frameAt} placeOf={placeOf} finest={mobile ? 2 : 1} memory={film.memory} transparent onReady={onReady} />
          </div>
        )}
      </div>
    </div>
  )
}
