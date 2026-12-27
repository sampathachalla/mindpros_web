// Plays the page by itself from one place to another, forwards or backwards, so
// the way there is seen as a film. Meanwhile everything marked
// data-story-text is hidden (index.css) and no new text comes in (TextMotion.js);
// the text of the last place comes when the page stands still.
// A wheel, a touch, a click or a key stops it: the visitor always has the scroll.
import { subscribeFrame } from '../animation/AnimationManager'
import { scrollToY } from './LenisProvider'

const SPEED = 1.25 // story seconds per second
const SOFT = 1.2 // seconds to get going, and to come to rest
const FADE = 400 // ms in which the hidden text may fade back in (index.css)

let stopNow = null
let fading = 0
const waiting = new Set()

export const isTravelling = () => stopNow !== null

// Calls fn each time a journey has ended. Returns a function that stops that.
export function onTravelEnd(fn) {
  waiting.add(fn)
  return () => waiting.delete(fn)
}

export const stopTravel = () => stopNow?.()

// yAt(k): the scroll position at a share (0..1) of the way. seconds: story seconds of the whole way.
// wait: seconds to stand at the start first.
export function travel(yAt, seconds, wait = 0) {
  stopTravel()
  const steady = seconds / SPEED
  const soft = Math.min(SOFT, steady)
  const length = steady + soft
  // Share of the way after t seconds: even speed, with a soft start and a soft stop.
  const wayAt = (t) => {
    if (t < 0) return 0
    if (t >= length) return 1
    if (t < soft) return (t * t) / (2 * soft * steady)
    if (t > length - soft) return 1 - (length - t) ** 2 / (2 * soft * steady)
    return (t - soft / 2) / steady
  }

  const root = document.documentElement
  let t = -wait
  const off = subscribeFrame((_, ms) => {
    t += Math.min(100, ms) / 1000
    const k = wayAt(t)
    scrollToY(yAt(k), { immediate: true })
    if (k === 1) stop()
  })
  const onKey = ({ key }) => { if (key !== 'Tab') stop() }
  function stop() {
    if (stopNow !== stop) return
    stopNow = null
    off()
    window.removeEventListener('wheel', stop)
    window.removeEventListener('pointerdown', stop, true)
    window.removeEventListener('keydown', onKey, true)
    root.dataset.travelling = 'ended'
    fading = setTimeout(() => { delete root.dataset.travelling }, FADE)
    waiting.forEach((fn) => fn())
  }
  stopNow = stop
  clearTimeout(fading)
  root.dataset.travelling = 'on'
  window.addEventListener('wheel', stop, { passive: true })
  window.addEventListener('pointerdown', stop, true)
  window.addEventListener('keydown', onKey, true)
}
