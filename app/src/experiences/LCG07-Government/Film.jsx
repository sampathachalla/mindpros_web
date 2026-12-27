// LCG07 · the rendered film behind the text. The clock says which picture. In
// the hall it also keeps the credentials' text under their platforms.
import { useCallback, useRef } from 'react'
import ScrollFilm from '../../core/rendering/ScrollFilm'
import { labels } from './components/P05-C03-ProcurementCredentials/labels'
import LeftScreen from './LeftScreen'
import MainScreen from './MainScreen'
import { clock, CUT, story } from './story/clock'
import { fps, frameUrl, INSIDE_MONITOR, pointInPicture, portInPicture, sameShot, SIZE, STEP, TOTAL, upright, wide } from './story/film'

// The player counts the pictures that exist: every STEP-th one of the film.
const frameAt = () => (clock.T * fps) / STEP
const urlFor = (n) => frameUrl(n * STEP)
const oneShot = (a, b) => sameShot(Math.min(TOTAL - 1, a * STEP), Math.min(TOTAL - 1, b * STEP))
const wideAt = (box, n) => wide(box, n * STEP)
const uprightAt = (box, n) => upright(box, n * STEP)

function placeLabels(rect) {
  if (clock.t < 26 || clock.t > CUT.table) return
  story.hx.forEach((x, i) => {
    const el = labels[i].current
    if (!el) return
    const p = INSIDE_MONITOR ? portInPicture(clock.T, i) : pointInPicture(clock.t, [x, 0, story.hallZ + 2])
    if (!p) return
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
      total={TOTAL / STEP}
      urlFor={urlFor}
      frameAt={frameAt}
      placeOf={phone ? uprightAt : wideAt}
      sameShot={oneShot}
      background="#020409"
      fade={phone}
      finest={phone ? 2 : 1}
      onPlace={onPlace}
      onReady={onReady}
    />
    {INSIDE_MONITOR && <LeftScreen rectRef={rectRef} />}
    <MainScreen rectRef={rectRef} />
    </>
  )
}
