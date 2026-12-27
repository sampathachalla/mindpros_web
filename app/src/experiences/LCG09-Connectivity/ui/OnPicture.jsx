// LCG09 · a layer exactly over the picture: what stands in it is placed in shares
// of the picture and stays on its key, letter or office at every screen size.
import { useEffect, useRef } from 'react'
import { onStory } from '../story/clock'
import { onPicture } from '../story/picture'
import styles from './text.module.css'

// only: seen just while the film stands on the picture of this story time.
export default function OnPicture({ children, ref: outer, only, ...props }) {
  const ref = useRef(null)
  useEffect(() => onPicture(({ x, y, width, height }) => {
    Object.assign(ref.current.style, { left: `${x}px`, top: `${y}px`, width: `${width}px`, height: `${height}px` })
  }), [])
  useEffect(() => (only === undefined ? undefined : onStory((T) => {
    ref.current.style.visibility = Math.abs(T - only) < 0.06 ? 'visible' : 'hidden'
  })), [only])
  return <div ref={(el) => { ref.current = el; if (outer) outer.current = el }} className={styles.picture} {...props}>{children}</div>
}
