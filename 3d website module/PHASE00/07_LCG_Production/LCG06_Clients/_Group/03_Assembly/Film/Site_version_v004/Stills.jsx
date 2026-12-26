// LCG06 · the test pictures in place of the film (owner, 2026-12-25): one still
// after another, changing with the text. When the whole film is rendered,
// ClientsStage goes back to <Film />, which takes the same props.
import { useEffect, useRef } from 'react'
import { fitRect } from '../../core/responsive/ViewportManager'
import { mix, onStory, story } from './story/clock'
import { focusAt, fps, SIZE, stillUrl, wideAt } from './story/film'
import { setPicture } from './story/picture'
import stills from './story/stills.json'

// stills.json (made by pack07.py): [on screen from this story time, picture of the film]
const STILLS = stills.map(([from, index]) => ({ from, T: index / fps, index }))
const SLIDE = 0.05 // a new picture comes from below by this share of its height: the way goes down
const MOVE = { duration: 520, easing: 'cubic-bezier(0.2, 0.7, 0.2, 1)' }

const placeOf = (box, phone, T) => {
  const focus = focusAt(T)
  if (!phone) return fitRect(box.width, box.height, SIZE.width, SIZE.height, { fit: 'cover', focal: { x: 0.5 + (focus - 0.5) * 2.6, y: 0.5 } })
  const all = wideAt(T) > 0.5 || T === story.stops.Figures // the whole network, or the three figures side by side
  const width = box.width / mix(0.66, 1, all ? 1 : 0)
  const height = (width * SIZE.height) / SIZE.width
  return { x: box.width / 2 - width * focus, y: Math.max(0, box.height * 0.27 - height / 2), width, height }
}

export default function Stills({ phone, onReady }) {
  const root = useRef(null)

  useEffect(() => {
    const images = [...root.current.children]
    let now = -1
    let rects = []
    const show = (T) => {
      const next = STILLS.findLastIndex(({ from }) => T >= from)
      if (next === now || next < 0) return
      const way = now < 0 ? 0 : Math.sign(next - now) * SLIDE
      if (way) {
        images[now].animate([{ transform: 'none' }, { transform: `translateY(${-way * 100}%)` }], MOVE)
        images[next].animate([{ transform: `translateY(${way * 100}%)` }, { transform: 'none' }], MOVE)
      }
      now = next
      images.forEach((el, i) => { el.style.opacity = i === now ? 1 : 0 })
      setPicture({ ...rects[now], index: STILLS[now].index, slide: way * rects[now].height, move: MOVE })
    }
    const resize = () => {
      if (!root.current) return
      const box = root.current.getBoundingClientRect()
      rects = STILLS.map(({ T }) => placeOf(box, phone, T))
      images.forEach((el, i) => {
        const { x, y, width, height } = rects[i]
        Object.assign(el.style, { left: `${x}px`, top: `${y}px`, width: `${width}px`, height: `${height}px` })
      })
      if (now >= 0) setPicture({ ...rects[now], index: STILLS[now].index, slide: 0 })
    }
    const observer = new ResizeObserver(resize)
    observer.observe(root.current)
    resize()
    const off = onStory(show)
    return () => {
      off()
      observer.disconnect()
    }
  }, [phone])

  return (
    <div ref={root} style={{ position: 'absolute', inset: 0, overflow: 'hidden' }}>
      {STILLS.map(({ index }, i) => (
        <img key={index} src={stillUrl(index)} alt="" decoding="async" onLoad={i === 0 ? onReady : undefined}
          style={{ position: 'absolute', maxWidth: 'none', opacity: 0, transition: 'opacity 0.45s ease' }} />
      ))}
    </div>
  )
}
