// LCG07 · a block of text on screen between two story times. It fades and rises
// in, fades out, and is hidden (also from the keyboard) in between.
import { useContext, useEffect, useRef } from 'react'
import { onStory, ss } from '../story/clock'
import { StillContext } from './still'
import styles from './text.module.css'

const PLACES = { left: styles.left, top: styles.top, panel: styles.panelPlace, label: styles.label }

export default function Cue({ from, to, place = 'left', shade = true, enter, children, ref }) {
  const still = useContext(StillContext)
  const own = useRef(null)
  const back = useRef(null)

  useEffect(() => {
    if (still) return undefined
    return onStory((T) => {
      const el = own.current
      const opacity = ss(from, from + 0.6, T) * (1 - ss(to - 0.45, to, T))
      el.style.opacity = opacity
      el.style.visibility = opacity > 0.01 ? 'visible' : 'hidden'
      if (back.current) back.current.style.opacity = opacity
      const k = ss(from, from + 0.9, T)
      el.style.setProperty('--rise', `${(1 - k) * 20}px`)
      enter?.(el, k)
    })
  }, [still, from, to, enter])

  if (still) return <div className={styles.flow}>{children}</div>
  return (
    <>
      {shade && place !== 'label' && <div ref={back} className={place === 'top' ? styles.shadeTop : place === 'panel' ? styles.shadePanel : styles.shadeLeft} />}
      <div ref={(el) => { own.current = el; if (ref) ref.current = el }} className={PLACES[place]}>{children}</div>
    </>
  )
}
