// LCG07 · the rendered film behind the text. The clock says which picture. In
// the hall it also keeps the credentials' text under their platforms.
import { useCallback, useRef } from 'react'
import ScrollFilm from '../../core/rendering/ScrollFilm'
import { labels } from './components/P05-C03-ProcurementCredentials/labels'
import MainScreen from './MainScreen'
import { clock, CUT, story } from './story/clock'
import { fps, frameUrl, pointInPicture, sameShot, SIZE, TOTAL, upright, wide } from './story/film'

const frameAt = () => clock.T * fps

function placeLabels(rect) {
  if (clock.t < 26 || clock.t > CUT.table) return
  story.hx.forEach((x, i) => {
    const el = labels[i].current
    if (!el) return
    const p = pointInPicture(clock.t, [x, 0, story.hallZ + 2])
    el.style.left = `${rect.x + p.x * rect.width}px`
    el.style.top = `${rect.y + p.y * rect.height}px`
  })
}

export default function Film({ phone, onReady }) {
  const rectRef = useRef(null)
  const onPlace = useCallback((rect) => {
    rectRef.current = rect
    placeLabels(rect)
  }, [])
  return (
    <>
    <ScrollFilm
      label="LCG07 film"
      size={SIZE}
      total={TOTAL}
      urlFor={frameUrl}
      frameAt={frameAt}
      placeOf={phone ? upright : wide}
      sameShot={sameShot}
      background="#020409"
      fade={phone}
      finest={phone ? 2 : 1}
      onPlace={onPlace}
      onReady={onReady}
    />
    <MainScreen rectRef={rectRef} />
    </>
  )
}
