// LCG09 · Play or pause, the way through the scenes, and the skip link to the form.
import { useEffect, useRef, useState } from 'react'
import { clamp, clock, FORM_AT, goTo, HOLD, onStory, play, story } from '../story/clock'
import { openForm } from '../story/form'
import styles from './controls.module.css'

const STOPS = [['Keyboard', 0, 1], ['Need', 10, 11.2], ['Offices', 30, 33], ['Channels', 50, 53.8], ['Direction', 72, 75.4], ['Form', 94, FORM_AT]] // [name, scene start, first full picture]

export default function Controls() {
  const [playing, setPlaying] = useState(false)
  const stop = useRef(null)
  const bars = useRef([])

  useEffect(() => onStory((T) => {
    bars.current.forEach((bar, i) => {
      const [from, to] = [STOPS[i][1], STOPS[i + 1]?.[1] ?? story.dur]
      if (bar) bar.style.transform = `scaleX(${clamp((T - from) / (to - from))})`
    })
  }), [])
  useEffect(() => () => stop.current?.(), [])

  const toggle = () => {
    if (playing) {
      stop.current()
      return
    }
    // The story waits at the form: from there the visitor takes over.
    const start = clock.T >= HOLD - 0.1 ? 0 : clock.T
    setPlaying(true)
    stop.current = play(start, FORM_AT, () => setPlaying(false))
  }

  return (
    <>
      <button type="button" className={styles.skip} onClick={openForm}>Skip to form</button>
      <div className={styles.bar}>
        <button type="button" className={styles.play} onClick={toggle}>{playing ? 'Pause' : 'Play'}</button>
        <nav className={styles.nav} aria-label="Contact scenes">
          {STOPS.map(([name, , T], i) => (
            <button key={name} type="button" aria-label={name} onClick={() => { stop.current?.(); goTo(T) }}>
              <span className={styles.line}><span ref={(el) => { bars.current[i] = el }} /></span>
              <span className={styles.name}>{name}</span>
            </button>
          ))}
        </nav>
      </div>
    </>
  )
}
