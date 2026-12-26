// LCG07 · the rendered film behind the text. The clock says which picture. In
// the hall it also keeps the credentials' text under their platforms.
import ScrollFilm from '../../core/rendering/ScrollFilm'
import { fitRect } from '../../core/responsive/ViewportManager'
import { labels } from './components/P05-C03-ProcurementCredentials/labels'
import { clock, CUT, story } from './story/clock'
import { fps, frameUrl, phonePart, pointInPicture, sameShot, SIZE, TOTAL } from './story/film'

const frameAt = () => clock.T * fps
const wide = (box) => fitRect(box.width, box.height, SIZE.width, SIZE.height, { fit: 'cover' })
const upright = (box, i) => {
  const { middle, share } = phonePart(i / fps)
  const width = box.width / share
  const height = (width * SIZE.height) / SIZE.width
  return { x: Math.min(0, Math.max(box.width - width, box.width / 2 - width * middle)), y: Math.max(0, box.height * 0.32 - height / 2), width, height }
}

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
  return (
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
      onPlace={placeLabels}
      onReady={onReady}
    />
  )
}
