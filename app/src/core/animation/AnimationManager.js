// One shared frame loop for every cinematic player. It rides on gsap.ticker
// (which Lenis also uses), so the site never runs a second requestAnimationFrame
// loop. The ticker is attached only while at least one subscriber exists.
import { getGSAP } from './GSAPController'

const subscribers = new Set()
let attached = false

function tick(time, deltaTime, frame) {
  for (const fn of subscribers) fn(time, deltaTime, frame)
}

export function subscribeFrame(fn) {
  const { gsap } = getGSAP()
  subscribers.add(fn)
  if (!attached) {
    gsap.ticker.add(tick)
    attached = true
  }
  return () => {
    subscribers.delete(fn)
    if (attached && subscribers.size === 0) {
      gsap.ticker.remove(tick)
      attached = false
    }
  }
}

export function frameSubscriberCount() {
  return subscribers.size
}
