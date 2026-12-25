// LCG03 + LCG04 · a block of text on screen between two story times. It is hidden
// (also from the keyboard) outside them. On still pages it stands in normal flow.
import { useContext, useEffect, useRef } from 'react'
import { onStory, ss } from '../story/clock'
import { StillContext } from './still'
import styles from './text.module.css'

export default function Cue({ id, from, to, picture, children }) {
  const still = useContext(StillContext)
  const text = useRef(null)
  const shade = useRef(null)

  useEffect(() => {
    if (still) return undefined
    return onStory((T) => {
      const opacity = ss(from, from + 0.45, T) * (1 - ss(to - 0.35, to, T))
      text.current.style.opacity = opacity
      text.current.style.visibility = opacity > 0.01 ? 'visible' : 'hidden'
      text.current.style.transform = `translateY(${(1 - ss(from, from + 0.6, T)) * 16}px)`
      shade.current.style.opacity = opacity
    })
  }, [still, from, to])

  if (still) {
    return (
      <div id={id} className={styles.flow}>
        {picture && <img className={styles.picture} src={picture} width="1280" height="720" alt="" loading="lazy" />}
        {children}
      </div>
    )
  }
  return (
    <>
      <div ref={shade} className={styles.shade} />
      <div ref={text} className={styles.cue}>{children}</div>
    </>
  )
}
