// LCG03 + LCG04 · Play or pause, the way through the components, and the skip link.
import { useEffect, useRef, useState } from 'react'
import { clamp, clock, onStory, play, SCENES, story } from '../story/clock'
import styles from './controls.module.css'
import { goShot } from './travel'

const STOPS = [['Capabilities', '01'], ['Six capabilities', '02A'], ['Staffing', '03'], ['Models', '04A'], ['Process', '05A'], ['Insights', '06'], ['Perspectives', '07A'], ['AI services', '08'], ['Use cases', '09A'], ['Delivery', '10A']]
  .map(([name, shot]) => ({ name, shot, from: name === 'Insights' ? story.shots.IN.from : story.shots[shot].from }))

export default function Controls({ onSkip }) {
  const [playing, setPlaying] = useState(false)
  const stop = useRef(null)
  const bars = useRef([])

  useEffect(() => onStory((T) => {
    bars.current.forEach((bar, i) => {
      const { from } = STOPS[i]
      const to = STOPS[i + 1]?.from ?? story.dur
      if (bar) bar.style.transform = `scaleX(${clamp((T - from) / (to - from))})`
    })
  }), [])
  useEffect(() => () => stop.current?.(), [])

  const toggle = () => {
    if (playing) {
      stop.current()
      return
    }
    setPlaying(true)
    stop.current = play(clock.T >= SCENES.at(-1).to - 0.5 ? 0 : clock.T, story.dur, () => setPlaying(false))
  }

  return (
    <>
      <button type="button" className={styles.skip} onClick={onSkip}>Skip to products</button>
      <div className={styles.bar}>
        <button type="button" className={styles.play} onClick={toggle}>{playing ? 'Pause' : 'Play'}</button>
        <nav className={styles.nav} aria-label="Capabilities and insights">
          {STOPS.map(({ name, shot }, i) => (
            <button key={shot} type="button" aria-label={name} onClick={() => { stop.current?.(); goShot(shot) }}>
              <span className={styles.line}><span ref={(el) => { bars.current[i] = el }} /></span>
              <span className={styles.name}>{name}</span>
            </button>
          ))}
        </nav>
      </div>
    </>
  )
}
