// LCG07 · Play or pause, the way through the scenes, and the contract link.
// Play moves the page itself, one story second per second; any wheel, touch or
// arrow key stops it, so the visitor always has the scroll.
import { useEffect, useRef, useState } from 'react'
import { subscribeFrame } from '../../../core/animation/AnimationManager'
import { scrollToY } from '../../../core/scrolling/LenisProvider'
import { CONTRACT_URL } from '../group.config'
import { clamp, clock, goTo, onStory, story, VH_PER_SECOND } from '../story/clock'
import styles from './controls.module.css'

const STOPS = [['Monitor', 0], ['District', 9.8], ['Contract', 22.8], ['Credentials', 43.5], ['Delivery', 55], ['Reveal', 77]]
const KEYS = ['ArrowDown', 'ArrowUp', 'PageDown', 'PageUp', 'Home', 'End']

export default function Controls() {
  const [playing, setPlaying] = useState(false)
  const bars = useRef([])

  useEffect(() => onStory((T) => {
    bars.current.forEach((bar, i) => {
      const [from, to] = [STOPS[i][1], STOPS[i + 1]?.[1] ?? story.dur]
      if (bar) bar.style.transform = `scaleX(${clamp((T - from) / (to - from))})`
    })
  }), [])

  useEffect(() => {
    if (!playing) return undefined
    let y = window.scrollY
    const stop = () => setPlaying(false)
    const onKey = (e) => KEYS.includes(e.key) && stop()
    const off = subscribeFrame((_, ms) => {
      y += (Math.min(100, ms) / 1000) * (VH_PER_SECOND / 100) * window.innerHeight
      scrollToY(y, { immediate: true })
      if (clock.T >= story.dur - 0.05) stop()
    })
    window.addEventListener('wheel', stop, { passive: true })
    window.addEventListener('touchmove', stop, { passive: true })
    window.addEventListener('keydown', onKey)
    return () => {
      off()
      window.removeEventListener('wheel', stop)
      window.removeEventListener('touchmove', stop)
      window.removeEventListener('keydown', onKey)
    }
  }, [playing])

  const toggle = () => {
    if (!playing && clock.T >= story.dur - 0.1) goTo(0, { immediate: true })
    setPlaying(!playing)
  }
  const visit = (T) => {
    setPlaying(false)
    goTo(T, { immediate: true })
  }

  return (
    <>
      <a className={styles.contract} href={CONTRACT_URL} target="_blank" rel="noopener noreferrer">View contract DIR-CPO-5652</a>
      <div className={styles.bar}>
        <button type="button" className={styles.play} onClick={toggle}>{playing ? 'Pause' : 'Play'}</button>
        <nav className={styles.nav} aria-label="Government scenes">
          {STOPS.map(([name, T], i) => (
            <button key={name} type="button" aria-label={name} onClick={() => visit(T)}>
              <span className={styles.line}><span ref={(el) => { bars.current[i] = el }} /></span>
              <span className={styles.name}>{name}</span>
            </button>
          ))}
        </nav>
      </div>
    </>
  )
}
