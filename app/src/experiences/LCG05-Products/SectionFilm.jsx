// LCG05 · a short rendered film inside a section (P04-C03, P04-C05). It plays
// with the scroll: it starts as its place comes into the screen and ends when
// that place stands in the middle; scrolling back plays it backwards.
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
const BASE = `${import.meta.env.BASE_URL}cinematic/LCG05/_group/film_v003/`
const START = 0.95 // the film's top edge is here on the screen (share of its height) ...
const END = 0.46 // ... and its middle here when it has ended
const placeOf = (box) => ({ x: 0, y: 0, width: box.width, height: box.height })

export default function SectionFilm({ name, className = '' }) {
  const film = FILMS[name.slice(0, 3)]
  const { reducedMotion, mobile } = useDeviceProfile()
  const root = useRef(null)
  const shown = useRef(-1)
  const [near, setNear] = useState(false) // close enough to load pictures; far away they are released
  const [ready, setReady] = useState(false)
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

  // The film follows the scroll with a little weight.
  const frameAt = useMemo(() => (ms) => {
    const { top, height } = root.current.getBoundingClientRect()
    const from = window.innerHeight * START
    const to = window.innerHeight * END - height / 2
    const goal = Math.min(1, Math.max(0, (from - top) / (from - to))) * (film.total - 1)
    if (shown.current < 0 || Math.abs(goal - shown.current) < 0.02) shown.current = goal
    else shown.current += (goal - shown.current) * (1 - Math.exp(-Math.min(100, ms) * 0.009))
    return shown.current
  }, [film])
  const onReady = useCallback(() => setReady(true), [])

  return (
    <div ref={root} className={`${styles.film} ${className}`} style={{ aspectRatio: `${film.width} / ${film.height}` }} aria-hidden="true">
      {/* The still steps aside once the film shows: both are see-through and would show twice. */}
      <img src={urlFor(reducedMotion ? film.total - 1 : 0)} width={film.width} height={film.height} alt="" loading="lazy" decoding="async" style={{ visibility: near && ready ? 'hidden' : 'visible' }} />
      {near && !reducedMotion && (
        <div className={styles.moving} data-ready={ready}>
          <ScrollFilm label={`LCG05 ${name}`} size={film} total={film.total} urlFor={urlFor} frameAt={frameAt} placeOf={placeOf} finest={mobile ? 2 : 1} memory={film.memory} transparent onReady={onReady} />
        </div>
      )}
    </div>
  )
}
