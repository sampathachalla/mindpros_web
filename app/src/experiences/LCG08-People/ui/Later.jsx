// LCG08 · a line inside a text block that appears a little after the block.
// data-own-motion: the block's line motion (core/animation/TextMotion) leaves it alone.
import { useContext, useEffect, useRef } from 'react'
import { onStory } from '../story/clock'
import { StillContext } from './still'

export default function Later({ at, as: Tag = 'span', className, children }) {
  const still = useContext(StillContext)
  const ref = useRef(null)
  useEffect(() => (still ? undefined : onStory((T) => { 
    const on = T >= at + 0.1
    ref.current.style.opacity = on ? 1 : 0
    ref.current.style.transform = on ? 'none' : 'translateY(22px)'
    ref.current.style.transition = on ? 'opacity 0.8s ease-out, transform 0.8s cubic-bezier(0.22, 1, 0.36, 1)' : 'none'
  })), [still, at])
  return <Tag ref={ref} className={className} data-own-motion="">{children}</Tag>
}
