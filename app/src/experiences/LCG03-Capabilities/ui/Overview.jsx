// LCG03 + LCG04 · the overview buttons. Each stands on its 3D part (choices.js
// moves it there every frame) and opens that shot directly.
import { useEffect, useRef } from 'react'
import { onStory, ss } from '../story/clock'
import { CHOICES, KEYS } from '../story/keys'
import { buttons } from './choices'
import styles from './controls.module.css'
import { visit } from './travel'

const register = (shot) => (el) => {
  if (el) buttons.set(shot, el)
  else buttons.delete(shot)
}

export default function Overview() {
  const groups = useRef([])
  useEffect(() => onStory((T) => {
    CHOICES.forEach(({ from, to }, i) => {
      const opacity = ss(from, from + 0.4, T) * (1 - ss(to - 0.3, to, T))
      const { style } = groups.current[i]
      style.opacity = opacity
      style.visibility = opacity > 0.01 ? 'visible' : 'hidden'
    })
  }), [])
  return CHOICES.map(({ from, items }, i) => (
    <div key={from} ref={(el) => { groups.current[i] = el }} className={styles.choices} data-close={items.length === KEYS.length}>
      {items.map(({ shot, name }, n) => (
        <button key={shot} ref={register(shot)} type="button" onClick={() => visit(`CHOICE_${shot}`)}>
          <span className={styles.dot} aria-hidden="true">{n + 1}</span>
          <span className={styles.choice}>{name}</span>
        </button>
      ))}
    </div>
  ))
}
