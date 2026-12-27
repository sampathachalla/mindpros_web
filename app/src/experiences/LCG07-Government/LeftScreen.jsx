// LCG07 · the endless government scene (Scene0000.jsx) on the upright monitor while the film
// starts in front of it, and again on the way out: there it slowly comes back on the dark screen. As the camera moves in it fades to dark glass, and
// the board that the film shows behind it builds itself. A click on the desk brings the same fade (phase00/DeskScreens.jsx).
// leftScreen.json has the screen's corners in every picture (production: Film/Scripts/monitor_zoom.py).
import { useEffect, useRef, useState } from 'react'
import { subscribeFrame } from '../../core/animation/AnimationManager'
import { cornersToMatrix3d, placeCorners } from '../phase00/screenGeometry'
import Scene0000 from './Scene0000'
import { clock, ss } from './story/clock'
import { fps } from './story/film'
import corners from './story/leftScreen.json'

const WIDTH = 576
const HEIGHT = 1024
const FADE = [0.45, 2.45] // story seconds, on the way in; the same in phase00/DeskScreens.jsx (CREDENTIALS_FADE)
const RETURN = [78.8, 81.6] // on the way out

// rectRef: where the film's picture stands (Film.jsx).
export default function LeftScreen({ rectRef }) {
  const ref = useRef(null)
  const [on, setOn] = useState(false)

  useEffect(() => subscribeFrame(() => {
    if (!ref.current) return // a jump has just taken the section off the page
    const at = clock.T * fps
    const i = Math.floor(at)
    const a = corners[i]
    const light = clock.T < 40 ? 1 - ss(...FADE, clock.T) : ss(...RETURN, clock.T)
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
      <Scene0000 on={on} />
    </div>
  )
}
