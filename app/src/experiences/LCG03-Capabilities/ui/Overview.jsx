// LCG03 + LCG04 · the overviews. The six capabilities stand in the text column
// while the camera sees the whole pad; the other buttons stand on their 3D part
// (choices.js moves them there every frame). Each opens its shot directly.
import { useEffect, useRef } from 'react'
import { onStory, ss } from '../story/clock'
import { CHOICES, KEYS } from '../story/keys'
import Capabilities from './Capabilities'
import { buttons } from './choices'
import styles from './controls.module.css'
import text from './text.module.css'
import { visit } from './travel'

const register = (shot) => (el) => {
  if (el) buttons.set(shot, el)
  else buttons.delete(shot)
}

export default function Overview() {
  const groups = useRef([])
  useEffect(() => onStory((T) => {
    CHOICES.forEach(({ when }, i) => {
      const now = when.find(({ from, to }) => T > from && T < to)
      const opacity = now ? ss(now.from, now.from + 0.4, T) * (1 - ss(now.to - 0.3, now.to, T)) : 0
      const { style } = groups.current[i]
      if (now?.next >= 0) groups.current[i].querySelectorAll('button').forEach((el, n) => { el.dataset.next = n === now.next })
      style.opacity = opacity
      style.visibility = opacity > 0.01 ? 'visible' : 'hidden'
    })
  }), [])
  return CHOICES.map(({ items }, i) => (items === KEYS ? (
    <div key="capabilities" ref={(el) => { groups.current[i] = el }} className={styles.overview} data-story-text>
      <div className={text.shade} style={{ opacity: 1 }} />
      <div className={text.cue} style={{ opacity: 1, visibility: 'inherit' }}>
        <p className={text.label}>MindPROS capabilities</p>
        <Capabilities />
      </div>
    </div>
  ) : (
    <div key={items[0].shot} ref={(el) => { groups.current[i] = el }} className={`${styles.overview} ${styles.choices}`} data-story-text>
      {items.map(({ shot, name }, n) => (
        <button key={shot} ref={register(shot)} type="button" onClick={() => visit(`CHOICE_${shot}`)}>
          <span className={styles.dot} aria-hidden="true">{n + 1}</span>
          <span className={styles.choice}>{name}</span>
        </button>
      ))}
    </div>
  )))
}
