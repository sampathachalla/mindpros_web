// LCG09 · play or pause, the way through the scenes, back to the keyboard, back
// to the workstation, and the skip link to the form.
import { useEffect, useRef, useState } from 'react'
import { scrollToY } from '../../../core/scrolling/LenisProvider'
import { clamp, clock, FORM_AT, goTo, onStory, play, REST, stopPlay, story } from '../story/clock'
import { openForm } from '../story/form'
import { back, resting } from '../story/ways'
import styles from './controls.module.css'

const STOPS = [['Keyboard', 2, 10.95], ['Global presence', 11, 22], ['Contact channels', 25, 36.5], ['Inquiry guidance', 39, 50.7], ['Contact form', 53, FORM_AT]] // [name, scene start, first full picture]

// From the whole keyboard the camera rises to the desk; then the page goes back to the workstation.
function leave() {
  if (goTo(REST)) play(REST, story.dur, (done) => done && scrollToY(0, { immediate: true }))
}

export default function Controls() {
  const [playing, setPlaying] = useState(false)
  const bars = useRef([])
  const home = useRef(null)

  useEffect(() => onStory((T) => {
    bars.current.forEach((bar, i) => {
      const [from, to] = [STOPS[i][1], STOPS[i + 1]?.[1] ?? story.dur]
      if (bar) bar.style.transform = `scaleX(${clamp((T - from) / (to - from))})`
    })
    home.current.style.visibility = T > 11.5 && T < 60.5 && !resting(T) ? 'visible' : 'hidden'
  }), [])
  useEffect(() => stopPlay, [])

  const toggle = () => {
    if (playing) {
      stopPlay()
      return
    }
    // The story waits at the form: from there the visitor takes over.
    play(clock.T >= FORM_AT - 0.1 ? 2 : clock.T, FORM_AT, () => setPlaying(false))
    setPlaying(true)
  }

  return (
    <>
      <div className={styles.top}>
        <button ref={home} type="button" className={styles.link} onClick={back}>Back to keyboard</button>
        <button type="button" className={styles.link} onClick={leave}>Return to workstation</button>
        <button type="button" className={styles.link} onClick={openForm}>Skip to form</button>
      </div>
      <div className={styles.bar}>
        <button type="button" className={styles.play} onClick={toggle}>{playing ? 'Pause' : 'Play'}</button>
        <nav className={styles.nav} aria-label="Contact scenes">
          {STOPS.map(([name, , T], i) => (
            <button key={name} type="button" aria-label={name} onClick={() => goTo(T)}>
              <span className={styles.line}><span ref={(el) => { bars.current[i] = el }} /></span>
              <span className={styles.name}>{name}</span>
            </button>
          ))}
        </nav>
      </div>
    </>
  )
}
