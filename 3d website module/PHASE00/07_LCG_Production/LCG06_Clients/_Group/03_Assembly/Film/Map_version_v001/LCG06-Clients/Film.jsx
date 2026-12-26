// LCG06 · the rendered film behind the logos and the text. The clock says which
// picture; two neighbours are blended so slow scrolling stays smooth.
import { useEffect, useRef } from 'react'
import { subscribeFrame } from '../../core/animation/AnimationManager'
import FilmLoader from '../../core/loading/FilmLoader'
import FrameCache from '../../core/loading/FrameCache'
import { frameCacheBudgetBytes } from '../../core/responsive/DeviceProfile'
import { cappedDPR, fitRect } from '../../core/responsive/ViewportManager'
import { clock, mix } from './story/clock'
import { focusAt, fps, frameUrl, SIZE, TOTAL, wideAt } from './story/film'
import { setPicture } from './story/picture'

// Wide screens: the whole picture; what does not fit is cut on the side of the
// text. Upright ones: the part with the clients, above the text.
const placeOf = (box, phone, T) => {
  const focus = focusAt(T)
  if (!phone) return fitRect(box.width, box.height, SIZE.width, SIZE.height, { fit: 'cover', focal: { x: 0.5 + (focus - 0.5) * 2.6, y: 0.5 } })
  const width = box.width / mix(0.66, 1, wideAt(T))
  const height = (width * SIZE.height) / SIZE.width
  return { x: box.width / 2 - width * focus, y: Math.max(0, box.height * 0.27 - height / 2), width, height }
}

export default function Film({ phone, onReady }) {
  const ref = useRef(null)

  useEffect(() => {
    const canvas = ref.current
    const ctx = canvas.getContext('2d', { alpha: false })
    const budget = frameCacheBudgetBytes()
    const room = Math.max(12, Math.floor(budget / (SIZE.width * SIZE.height * 4)))
    const cache = new FrameCache({ label: 'LCG06-film', maxBytes: budget, maxFrames: room })
    let dirty = true
    let shown = false
    let at = -1
    let box = null
    let rect = null
    let dpr = 1
    let speed = 0 // pictures per second
    const loader = new FilmLoader({
      urlFor: frameUrl,
      cache,
      total: TOTAL,
      finest: phone ? 2 : 1,
      reach: phone ? 120 : 240,
      onLoaded: () => { dirty = true },
      onError: (i, error) => console.error(`LCG06 film, picture ${i}:`, error.message),
    })

    const place = () => {
      rect = placeOf(box, phone, clock.T)
      setPicture(rect)
      dirty = true
    }
    const resize = () => {
      box = canvas.parentElement.getBoundingClientRect()
      dpr = cappedDPR(1.5)
      canvas.width = Math.max(1, Math.round(box.width * dpr))
      canvas.height = Math.max(1, Math.round(box.height * dpr))
      place()
    }
    const observer = new ResizeObserver(resize)
    observer.observe(canvas.parentElement)
    resize()

    const paint = (entry, alpha) => {
      ctx.globalAlpha = alpha
      ctx.drawImage(entry.image, rect.x * dpr, rect.y * dpr, rect.width * dpr, rect.height * dpr)
      ctx.globalAlpha = 1
    }
    // On phones the upper and lower edges of the picture fade out.
    const fade = (y, height, from, to) => {
      const strip = ctx.createLinearGradient(0, y * dpr, 0, (y + height) * dpr)
      strip.addColorStop(0, `rgb(2 3 4 / ${from})`)
      strip.addColorStop(1, `rgb(2 3 4 / ${to})`)
      ctx.fillStyle = strip
      ctx.fillRect(0, y * dpr, canvas.width, height * dpr)
    }

    const off = subscribeFrame((_, ms) => {
      const exact = Math.min(TOTAL - 1, clock.T * fps)
      const base = Math.floor(exact)
      const moved = exact - at
      const jumped = at < 0 || Math.abs(moved) > 60
      speed = jumped ? 0 : speed + ((moved * 1000) / Math.max(1, ms) - speed) * Math.min(1, ms / 80)
      if (jumped || base !== Math.floor(at) || loader.stepFor(speed) !== loader.step) loader.aim(exact, speed)
      if (moved) {
        at = exact
        place()
      }
      if (!dirty) return
      dirty = false
      const near = cache.has(base) ? base : cache.nearest(base)
      ctx.fillStyle = '#020304'
      ctx.fillRect(0, 0, canvas.width, canvas.height)
      if (!cache.has(near)) return
      paint(cache.get(near), 1)
      if (near === base && exact > base && cache.has(base + 1)) paint(cache.get(base + 1), exact - base)
      if (phone) {
        fade(rect.y - 1, rect.height * 0.12, 1, 0)
        fade(rect.y + rect.height * 0.8, rect.height * 0.2 + 1, 0, 1)
      }
      if (!shown) {
        shown = true
        onReady()
      }
    })

    return () => {
      off()
      observer.disconnect()
      loader.dispose()
      cache.dispose()
    }
  }, [phone, onReady])

  return <canvas ref={ref} style={{ display: 'block', width: '100%', height: '100%' }} />
}
