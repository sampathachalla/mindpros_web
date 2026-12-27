// LCG07 · Scene0000, the contract and the company credentials on the upright desk
// monitor, on whenever that monitor is in the picture: one after another in an endless
// round, as the products on the main monitor (LCG05 Scene00000). On a dark floor
// a light builds one metal sign after another, for each text its own.
// Pictures: Film/Scripts/monitor_loop_v002.py, five shots that start and end with the empty floor. A credential the owner has not
// confirmed is left out for visitors, with its pictures.
// It lies over the dark glass: it plays on while the camera moves in, and slowly
// fades; behind the glass the board then builds itself (phase00/DeskScreens.jsx, LeftScreen.jsx).
import { useEffect, useRef, useState } from 'react'
import { loadImage, releaseImage } from '../../core/loading/AssetLoader'
import { prefersReducedMotion } from '../../core/animation/GSAPController'
import { intro as contract } from './components/P05-C02-FeaturedContract/content'
import { credentials, intro } from './components/P05-C03-ProcurementCredentials/content'
import { SHOW_UNCONFIRMED } from './group.config'
import { INSIDE_MONITOR } from './story/film'
import styles from './scene0000.module.css'

const W = 576
const H = 1024
const FRAMES = INSIDE_MONITOR ? 75 : 60 // pictures per shot
const REST = INSIDE_MONITOR ? 40 : 59 // the picture of a shot for visitors without motion
const FPS = 15
const SLOT = 5 // seconds per shot
const FADE = 0.6 // seconds in which a shot melts into the next, at the end of a slot
const AHEAD = 16 // pictures kept ready, about one second
const frameUrl = (n) => `${import.meta.env.BASE_URL}cinematic/LCG07/_group/${INSIDE_MONITOR ? 'monitor_loop_v002' : 'scene0000_v001'}/f_${String(n).padStart(5, '0')}.webp`

// `shot`: its place in the film.
const ITEMS = [
  { shot: 0, name: contract.headline.join(''), note: contract.body },
  ...credentials
    .map(({ title, value, note, confirmed }, i) => ({ shot: i + 1, title, name: value, note, confirmed }))
    .filter(({ confirmed }) => confirmed || SHOW_UNCONFIRMED),
]
const ease = (x) => x * x * (3 - 2 * x)

export default function Scene0000({ on = false }) {
  const canvas = useRef(null)
  const [index, setIndex] = useState(0)
  const [ready, setReady] = useState(false)

  useEffect(() => {
    if (!on) return undefined
    const controller = new AbortController()
    const still = prefersReducedMotion()
    const frames = new Map() // picture -> image, null while it loads or when it is missing
    const keep = (wanted, showing) => {
      for (const n of wanted) {
        if (frames.has(n)) continue
        frames.set(n, null)
        loadImage(frameUrl(n), { signal: controller.signal }).then(({ image }) => {
          if (controller.signal.aborted || !frames.has(n)) releaseImage(image)
          else frames.set(n, image)
        }).catch(() => {}) // a missing picture only leaves that picture out
      }
      for (const [n, image] of frames) {
        if (wanted.includes(n) || n === showing) continue
        releaseImage(image)
        frames.delete(n)
      }
    }
    // Picture p of the round, counted over the items that are shown.
    const total = ITEMS.length * FRAMES
    const film = (p) => ITEMS[Math.floor(p / FRAMES) % ITEMS.length].shot * FRAMES + (p % FRAMES)
    const ctx = canvas.current.getContext('2d')
    const draw = (n, opacity) => {
      if (!frames.get(n)) return
      ctx.globalAlpha = opacity
      ctx.drawImage(frames.get(n), 0, 0, W, H)
      ctx.globalAlpha = 1
    }
    const opening = still ? REST : 0
    let start = 0
    let last = -1 // the picture on the screen
    let shown = 0
    let raf = 0
    const tick = (now) => {
      raf = requestAnimationFrame(tick)
      if (!start) { // the round starts with its first picture
        keep(still ? [film(opening)] : Array.from({ length: AHEAD }, (_, i) => film(i)), -1)
        if (!frames.get(film(opening))) return
        start = now
        setIndex(0)
        setReady(true)
      }
      const t = (now - start) / 1000
      const k = Math.floor(t / SLOT) % ITEMS.length
      const local = t % SLOT
      if (k !== shown) {
        shown = k
        setIndex(k)
      }
      const at = still ? REST : Math.min(FRAMES - 1, local * FPS)
      const p = k * FRAMES + Math.floor(at)
      const next = film((((k + 1) % ITEMS.length) * FRAMES) + opening)
      if (frames.get(film(p))) last = film(p)
      keep(still ? [film(p), next] : Array.from({ length: AHEAD }, (_, i) => film((p + i) % total)), last)
      ctx.clearRect(0, 0, W, H)
      draw(last, 1)
      if (last === film(p) && at % 1) draw(last + 1, at % 1) // the next picture comes in little by little: no steps
      if (local > SLOT - FADE) draw(next, ease((local - SLOT + FADE) / FADE))
    }
    raf = requestAnimationFrame(tick)
    return () => {
      controller.abort()
      cancelAnimationFrame(raf)
      frames.forEach((image) => releaseImage(image))
      setReady(false)
    }
  }, [on])

  const item = ITEMS[index]
  return (
    <div className={styles.screen} data-on={on && ready}>
      <canvas ref={canvas} className={styles.film} width={W} height={H} />
      <p className={styles.title}>{intro.eyebrow}</p>
      <div key={index} className={styles.copy}>
        <p className={styles.name}>{item.name}</p>
        <p className={styles.note}>{item.title ? `${item.title}. ${item.note}` : item.note}</p>
      </div>
      <ol className={styles.dots}>
        {ITEMS.map(({ shot }, k) => <li key={shot} className={k === index ? styles.active : ''} />)}
      </ol>
    </div>
  )
}
