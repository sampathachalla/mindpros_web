// LCG06 · a block of text on screen between two story times; hidden outside them.
// Its lines come in one by one (core/animation/TextMotion).
import { useEffect, useRef } from 'react'
import { textMotion } from '../../../core/animation/TextMotion'
import { onStory, ss } from '../story/clock'
import styles from './clients.module.css'

export default function Cue({ from, to, side = 'left', children }) {
  const text = useRef(null)
  const shade = useRef(null)

  useEffect(() => {
    const motion = textMotion(text.current, from, to, shade.current)
    const off = onStory((T) => {
      if (motion) {
        motion.update(T)
        return
      }
      const opacity = ss(from, from + 0.35, T) * (1 - ss(to - 0.3, to, T))
      text.current.style.opacity = opacity
      text.current.style.visibility = opacity > 0.01 ? 'visible' : 'hidden'
      shade.current.style.opacity = opacity
    })
    return () => {
      off()
      motion?.revert()
    }
  }, [from, to])

  return (
    <>
      <div ref={shade} className={styles.shade} data-side={side} />
      <div ref={text} className={styles.cue} data-side={side}>{children}</div>
    </>
  )
}
