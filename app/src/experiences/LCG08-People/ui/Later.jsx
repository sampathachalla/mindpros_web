// LCG08 · a line inside a text block that appears a little after the block.
// data-own-motion: the block's line motion (core/animation/TextMotion) leaves it alone.
import { useContext, useEffect, useRef } from 'react'
import { onStory, ss } from '../story/clock'
import { StillContext } from './still'

export default function Later({ at, as: Tag = 'span', className, children }) {
  const still = useContext(StillContext)
  const ref = useRef(null)
  useEffect(() => (still ? undefined : onStory((T) => { ref.current.style.opacity = ss(at, at + 0.4, T) })), [still, at])
  return <Tag ref={ref} className={className} data-own-motion="">{children}</Tag>
}
