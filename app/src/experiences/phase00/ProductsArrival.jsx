// PHASE00 · The products opening (P04-C01) on the main desk monitor while the camera moves
// in to it: a copy of the section, whose headline and entries come in with the camera.
// At the end it covers the page, and DeskZoom.jsx changes over to the section itself.
import { useLayoutEffect, useRef } from 'react'
import { subscribeFrame } from '../../core/animation/AnimationManager'
import { getGSAP } from '../../core/animation/GSAPController'
import { pageOnMonitor } from './productsPlace'

const TEXT_FROM = 0.45 // share of the move at which the text starts

export default function ProductsArrival({ getZoom, box, monitor }) {
  const ref = useRef(null)

  useLayoutEffect(() => {
    const section = document.getElementById('P04-C01')
    if (!section) return undefined
    const { gsap } = getGSAP()
    const copy = section.cloneNode(true)
    for (const el of [copy, ...copy.querySelectorAll('*')]) {
      for (const name of ['id', 'data-scene-stage', 'data-component-id', 'data-lcg-id']) el.removeAttribute(name)
    }
    ref.current.replaceChildren(copy)
    const lines = copy.querySelectorAll('[data-line] > span')
    const others = copy.querySelectorAll('[data-fade]')
    // The section itself may still wait for its own entrance.
    gsap.set([...lines, ...others], { clearProps: 'transform,opacity' })
    const text = gsap.timeline({ paused: true })
    if (lines.length) text.from(lines, { yPercent: 120, duration: 1, ease: 'power3.out', stagger: 0.12 }, 0)
    if (others.length) text.from(others, { opacity: 0, y: 28, duration: 0.7, ease: 'power2.out', stagger: 0.06 }, 0.1)
    const off = subscribeFrame(() => {
      const zoom = getZoom()
      if (zoom) text.progress(Math.max(0, (zoom.progress - TEXT_FROM) / (1 - TEXT_FROM)))
    })
    return () => {
      off()
      text.kill()
    }
  }, [getZoom])

  const [x, y] = pageOnMonitor(box, monitor)
  return <div ref={ref} inert className="mp-products-arrival" style={{ width: box.width, height: box.height, transform: `translate(-50%, -50%) scale(${x}, ${y})` }} />
}
