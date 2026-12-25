// LCG09 · a layer exactly over the picture: what stands in it is placed in shares
// of the picture and stays on its key, letter or office at every screen size.
import { useEffect, useRef } from 'react'
import { onPicture } from '../story/picture'
import styles from './text.module.css'

export default function OnPicture({ children, ref: outer, ...props }) {
  const ref = useRef(null)
  useEffect(() => onPicture(({ x, y, width, height }) => {
    Object.assign(ref.current.style, { left: `${x}px`, top: `${y}px`, width: `${width}px`, height: `${height}px` })
  }), [])
  return <div ref={(el) => { ref.current = el; if (outer) outer.current = el }} className={styles.picture} {...props}>{children}</div>
}
