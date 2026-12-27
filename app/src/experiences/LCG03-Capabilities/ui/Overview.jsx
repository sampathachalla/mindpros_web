// LCG03 · the overviews: the six capabilities stand in the text column while
// the camera sees the whole pad. Each opens its shot directly.
import { useEffect, useRef } from 'react'
import { onStory, ss } from '../story/clock'
import { OVERVIEWS } from '../story/keys'
import Capabilities from './Capabilities'
import styles from './controls.module.css'
import text from './text.module.css'

export default function Overview() {
  const list = useRef(null)
  useEffect(() => onStory((T) => {
    const now = OVERVIEWS.find(({ from, to }) => T > from && T < to)
    const opacity = now ? ss(now.from, now.from + 0.4, T) * (1 - ss(now.to - 0.3, now.to, T)) : 0
    const { style } = list.current
    if (now) list.current.querySelectorAll('button').forEach((el, n) => { el.dataset.next = n === now.next })
    style.opacity = opacity
    style.visibility = opacity > 0.01 ? 'visible' : 'hidden'
  }), [])
  return (
    <div ref={list} className={styles.overview} data-story-text>
      <div className={text.shade} style={{ opacity: 1 }} />
      <div className={text.cue} style={{ opacity: 1, visibility: 'inherit' }}>
        <p className={text.label}>MindPROS capabilities</p>
        <Capabilities />
      </div>
    </div>
  )
}
