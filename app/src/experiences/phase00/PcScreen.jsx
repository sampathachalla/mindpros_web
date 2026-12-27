// PHASE00 · The PC's own screen, live: the visitor's date and time, and how long
// MindPROS has been at work, over a film from Blender (light streaks past the
// symbol; phase00_pc_screen_film.py). The film also holds the panels and blocks.
import { useEffect, useRef, useState } from 'react'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import styles from './pcScreen.module.css'

const dir = `${import.meta.env.BASE_URL}cinematic/phase00/pc-screen/v001/`
const FILM_SECONDS = 8
const SINCE = { year: 2013, month: 1 } // MindPROS was founded in January 2013

const two = (n) => String(n).padStart(2, '0')

function experience(now) {
  const months = (now.getFullYear() - SINCE.year) * 12 + now.getMonth() + 1 - SINCE.month
  return [Math.floor(months / 12), months % 12]
}

// One of the blue blocks of the film; its number drops in when it changes.
function Block({ x, y, value, label, corner }) {
  return (
    <div className={styles.block} style={{ left: x, top: y }}>
      <span key={value} className={styles.number}>{value}</span>
      {label && <span className={styles.label} data-corner={corner}>{label}</span>}
    </div>
  )
}

// LCG06 company figures (P02-C03 content) over the film's temperature card, which
// they hide: each counts up to its figure, rests, and starts again.
const FIGURES = [
  { to: 100, suffix: '+', caption: 'Active Enterprise Clients' },
  { to: 100, suffix: '+', caption: 'Organizations Supported' },
]
const COUNT_MS = 2400
const REST_MS = 2600

function Count({ to, suffix, running }) {
  const el = useRef(null)
  useEffect(() => {
    const show = (n) => { if (el.current) el.current.textContent = n >= to ? `${to}${suffix}` : String(n) }
    if (!running) { show(to); return undefined }
    let raf
    const start = performance.now()
    const step = (t) => {
      const p = Math.min(1, ((t - start) % (COUNT_MS + REST_MS)) / COUNT_MS)
      show(Math.round(to * (1 - (1 - p) ** 3)))
      raf = requestAnimationFrame(step)
    }
    raf = requestAnimationFrame(step)
    return () => cancelAnimationFrame(raf)
  }, [to, suffix, running])
  return <span ref={el} className={styles.figure}>{to}{suffix}</span>
}

// `playing` is false while the screen is out of sight: film and clock rest.
export default function PcScreen({ playing }) {
  const { reducedMotion, saveData } = useDeviceProfile()
  const still = reducedMotion || saveData
  const film = useRef(null)
  const [now, setNow] = useState(() => new Date())

  useEffect(() => {
    if (!playing) return undefined
    let timer
    const tick = () => {
      setNow(new Date())
      timer = setTimeout(tick, 1000 - (Date.now() % 1000))
    }
    tick()
    return () => clearTimeout(timer)
  }, [playing])

  useEffect(() => {
    if (still) return
    if (!playing) {
      film.current.pause()
      return
    }
    // By the clock, so the film goes on where the scene before left it.
    film.current.currentTime = (Date.now() / 1000) % FILM_SECONDS
    film.current.play().catch(() => {}) // without autoplay a still picture stays
  }, [playing, still])

  const [years, months] = experience(now)
  return (
    <div className={styles.screen}>
      {still
        ? <img src={`${dir}still.webp`} alt="" className={styles.film} />
        : <video ref={film} src={`${dir}film.mp4`} poster={`${dir}still.webp`} className={styles.film} muted loop playsInline preload="auto" />}
      <p className={styles.date}>{now.toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })}</p>
      <Block x={20} y={112} value={two(now.getHours() % 12 || 12)} label={now.getHours() < 12 ? 'AM' : 'PM'} corner />
      <Block x={238} y={112} value={two(now.getMinutes())} />
      <Block x={456} y={112} value={two(now.getSeconds())} />
      <Block x={129} y={1376} value={years} label={years === 1 ? 'YEAR' : 'YEARS'} />
      <Block x={347} y={1376} value={months} label={months === 1 ? 'MONTH' : 'MONTHS'} />
      <p className={styles.caption}>Industry experience</p>
      <div className={styles.foot} />
      <div className={styles.figures}>
        {FIGURES.map((f) => (
          <div key={f.caption} className={styles.stat}>
            <Count to={f.to} suffix={f.suffix} running={playing && !still} />
            <span className={styles.statCaption}>{f.caption}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
