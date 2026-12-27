// LCG09 · a block of text on screen between two story times. It is hidden (also
// from the keyboard) outside them. On still pages it stands in normal flow.
// Its lines come in one by one (core/animation/TextMotion), or, with reduced
// motion, the block fades and rises as one.
import { useContext, useEffect, useRef } from 'react'
import { textMotion } from '../../../core/animation/TextMotion'
import { onStory, ss } from '../story/clock'
import { StillContext } from './still'
import styles from './text.module.css'

// narrow: a dark area for short lines only.
// center: in the middle above the keyboard, inside OnPicture (the opening).
export default function Cue({ from, to, top = false, center = false, narrow = false, children }) {
  const still = useContext(StillContext)
  const text = useRef(null)
  const shade = useRef(null)

  useEffect(() => {
    if (still) return undefined
    const motion = textMotion(text.current, from, to, shade.current)
    const off = onStory((T) => {
      if (motion) {
        motion.update(T)
        return
      }
      const opacity = ss(from, from + 0.35, T) * (1 - ss(to - 0.3, to, T))
      text.current.style.opacity = opacity
      text.current.style.visibility = opacity > 0.01 ? 'visible' : 'hidden'
      text.current.style.transform = `translateY(${(1 - ss(from, from + 0.5, T)) * 14}px)`
      shade.current.style.opacity = opacity
    })
    return () => {
      off()
      motion?.revert()
    }
  }, [still, from, to])

  if (still) return <div className={styles.flow}>{children}</div>
  return (
    <>
      <div ref={shade} className={styles.shade} data-top={top} data-center={center} data-narrow={narrow} />
      <div ref={text} className={styles.cue} data-top={top} data-center={center}>{children}</div>
    </>
  )
}
