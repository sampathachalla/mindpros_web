// P08-C02 · Talent Network Introduction: the archive, then the overview with the
// names of its two sides. They become the choices once their scenes exist.
import { useContext, useEffect, useRef } from 'react'
import { onStory, ss } from '../../story/clock'
import { onPicture } from '../../story/picture'
import Cue from '../../ui/Cue'
import { StillContext } from '../../ui/still'
import text from '../../ui/text.module.css'
import { body, eyebrow, sides, title } from './content'

export const id = 'P08-C02'
export const name = 'Stay connected'
export const picture = 14.9

function Sides() {
  const ref = useRef(null)
  useEffect(() => {
    const el = ref.current
    const offPicture = onPicture(({ x, y, width, height }) => {
      el.style.left = `${x}px`
      el.style.top = `${y}px`
      el.style.width = `${width}px`
      el.style.height = `${height}px`
    })
    const offStory = onStory((T) => {
      const opacity = ss(17, 17.6, T)
      el.style.opacity = opacity
      el.style.visibility = opacity > 0.01 ? 'visible' : 'hidden'
    })
    return () => {
      offPicture()
      offStory()
    }
  }, [])
  return (
    <div ref={ref} className={text.picture}>
      {sides.map(({ label, x, y }) => <p key={label} className={text.side} style={{ left: `${x * 100}%`, top: `${y * 100}%` }}>{label}</p>)}
    </div>
  )
}

export function Overlay() {
  const still = useContext(StillContext)
  return (
    <>
      <Cue from={14.1} to={15.8}>
        <p className={text.eyebrow}>{eyebrow}</p>
        <h2 className={text.title}>{title}</h2>
        {body.map((line) => <p key={line} className={text.body}>{line}</p>)}
      </Cue>
      {still ? sides.map(({ label }) => <p key={label} className={text.body}>{label}</p>) : <Sides />}
    </>
  )
}
