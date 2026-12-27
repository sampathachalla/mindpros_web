// LCG07 · the products' carousel of the desk (LCG05 Scene00000), live on the main monitor
// wherever the film shows it: on the way into the vertical monitor and on the way out.
// mainScreen.json has the screen's corners in every picture (PHASE00/scripts/webcam_tail.py).
import { useEffect, useRef, useState } from 'react'
import { subscribeFrame } from '../../core/animation/AnimationManager'
import Scene00000 from '../LCG05-Products/Scene00000'
import { cornersToMatrix3d, placeCorners } from '../phase00/screenGeometry'
import { clock, ss } from './story/clock'
import { deskTime, fps } from './story/film'
import corners from './story/mainScreen.json'

const WIDTH = 1024
const HEIGHT = 576
const DIM = [85.7, 86.9] // story seconds: the screen goes dark as the camera comes to the webcam

// rectRef: where the film's picture stands (Film.jsx).
export default function MainScreen({ rectRef }) {
  const ref = useRef(null)
  const [on, setOn] = useState(false)

  useEffect(() => subscribeFrame(() => {
    if (!ref.current) return // a jump has just taken the section off the page
    const at = deskTime(clock.T) * fps
    const i = Math.floor(at)
    const a = corners[i]
    const light = 1 - ss(...DIM, clock.T)
    const shown = Boolean(a && rectRef.current && light > 0)
    setOn(shown)
    ref.current.style.visibility = shown ? 'visible' : 'hidden'
    if (!shown) return
    const b = corners[i + 1] ?? a
    const here = a.map((v, n) => v + (b[n] - v) * (at - i))
    ref.current.style.opacity = light
    ref.current.style.transform = cornersToMatrix3d(WIDTH, HEIGHT, placeCorners(here, rectRef.current))
  }), [rectRef])

  return (
    <div ref={ref} className="mp-desk-screen" style={{ width: WIDTH, height: HEIGHT }} aria-hidden="true">
      <Scene00000 on={on} />
    </div>
  )
}
