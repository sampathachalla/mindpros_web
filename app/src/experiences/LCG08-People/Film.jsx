// LCG08 · the rendered film behind the text. The clock says which picture; two
// neighbours are blended so slow scrolling stays smooth.
import { useEffect, useRef } from 'react'
import { subscribeFrame } from '../../core/animation/AnimationManager'
import FrameCache from '../../core/loading/FrameCache'
import FramePreloader from '../../core/loading/PreloadManager'
import { frameCacheBudgetBytes } from '../../core/responsive/DeviceProfile'
import { cappedDPR, fitRect } from '../../core/responsive/ViewportManager'
import { clock, mix, ss } from './story/clock'
import { fps, frameUrl, SIZE, TOTAL } from './story/film'
import { setPicture } from './story/picture'

// Wide screens: the whole picture; what does not fit is cut on the free left
// side, and on both sides in the overview. Upright ones: the picture above the text.
const placeOf = (box, phone, T) => {
  const overview = ss(15, 17, T)
  if (!phone) return fitRect(box.width, box.height, SIZE.width, SIZE.height, { fit: 'cover', focal: { x: mix(0.9, 0.5, overview), y: 0.5 } })
  const width = box.width / mix(0.68, 1, overview)
  const height = (width * SIZE.height) / SIZE.width
  return { x: box.width - width, y: Math.max(0, box.height * 0.3 - height / 2), width, height }
}

export default function Film({ phone, onReady }) {
  const ref = useRef(null)

  useEffect(() => {
    const canvas = ref.current
    const ctx = canvas.getContext('2d', { alpha: false })
    const budget = frameCacheBudgetBytes()
    const room = Math.max(12, Math.floor(budget / (SIZE.width * SIZE.height * 4)))
    const cache = new FrameCache({ label: 'LCG08-film', maxBytes: budget, maxFrames: room })
    let dirty = true
    let shown = false
    let at = -1
    let way = 1
    let box = null
    let rect = null
    let dpr = 1
    const preloader = new FramePreloader({
      urlFor: frameUrl,
      cache,
      total: TOTAL,
      ahead: Math.min(48, Math.floor(room * 0.6)),
      behind: Math.min(16, Math.floor(room * 0.2)),
      concurrency: 6,
      onLoaded: () => { dirty = true },
      onError: (i, error) => console.error(`LCG08 film, picture ${i}:`, error.message),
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

    const off = subscribeFrame(() => {
      const exact = Math.min(TOTAL - 1, clock.T * fps)
      const base = Math.floor(exact)
      if (exact !== at) {
        if (at >= 0) way = exact > at ? 1 : -1
        if (at < 0 || base !== Math.floor(at)) preloader.request(base, way)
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
      preloader.dispose()
      cache.dispose()
    }
  }, [phone, onReady])

  return <canvas ref={ref} style={{ display: 'block', width: '100%', height: '100%' }} />
}
