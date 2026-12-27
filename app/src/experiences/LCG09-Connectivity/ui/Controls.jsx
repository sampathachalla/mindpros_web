// LCG09 · back to the keyboard and back to the workstation.
import { useEffect, useRef } from 'react'
import { scrollToY } from '../../../core/scrolling/LenisProvider'
import { goTo, onStory, play, REST, stopPlay, story } from '../story/clock'
import { back, resting } from '../story/ways'
import styles from './controls.module.css'

// From the whole keyboard the camera rises to the desk; then the page goes back to the workstation.
function leave() {
  if (goTo(REST)) play(REST, story.dur, (done) => done && scrollToY(0, { immediate: true }))
}

export default function Controls() {
  const home = useRef(null)

  useEffect(() => onStory((T) => {
    home.current.style.visibility = T > 11.5 && T < 60.5 && !resting(T) ? 'visible' : 'hidden'
  }), [])
  useEffect(() => stopPlay, [])

  return (
    <div className={styles.top}>
      <button ref={home} type="button" className={styles.link} onClick={back}>Back to keyboard</button>
      <button type="button" className={styles.link} onClick={leave}>Return to workstation</button>
    </div>
  )
}
