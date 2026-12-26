// LCG06 · the test pictures in place of the film (owner, 2026-12-25): one still
// after another, changing with the text. When the whole film is rendered,
// ClientsStage goes back to <Film />, which takes the same props.
import { useEffect, useRef } from 'react'
import { fitRect } from '../../core/responsive/ViewportManager'
import { mix, onStory, story } from './story/clock'
import { focusAt, fps, SIZE, stillUrl, wideAt } from './story/film'
import { setPicture } from './story/picture'

const { signal } = story
// [on screen from this story time, picture of the film at this time]
const STILLS = [
  [0, 1.2],
  [2.45, 3.8], [4.7, 5.6], [6.5, 7.4], [8.3, 9.2],
  [10.9, 12.2], [13.2, 14.6], [15.6, 17],
  [signal.Government, 22], [22.7, 23.334], [signal.Healthcare, 25], [signal['Financial Services'], 26.54],
  [signal.Enterprise, 28.6], [29.9, 31.2], [32.4, 33.4], [signal.All, 35.4], [37, 39.2],
].map(([from, T]) => ({ from, T, index: Math.round(T * fps) }))

const placeOf = (box, phone, T) => {
  const focus = focusAt(T)
  if (!phone) return fitRect(box.width, box.height, SIZE.width, SIZE.height, { fit: 'cover', focal: { x: 0.5 + (focus - 0.5) * 2.6, y: 0.5 } })
  const all = wideAt(T) > 0.5 || T === 9.2 // the whole network, or the three figures side by side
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
      now = next
      images.forEach((el, i) => { el.style.opacity = i === now ? 1 : 0 })
      setPicture({ ...rects[now], index: STILLS[now].index })
    }
    const resize = () => {
      const box = root.current.getBoundingClientRect()
      rects = STILLS.map(({ T }) => placeOf(box, phone, T))
      images.forEach((el, i) => {
        const { x, y, width, height } = rects[i]
        Object.assign(el.style, { left: `${x}px`, top: `${y}px`, width: `${width}px`, height: `${height}px` })
      })
      if (now >= 0) setPicture({ ...rects[now], index: STILLS[now].index })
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
