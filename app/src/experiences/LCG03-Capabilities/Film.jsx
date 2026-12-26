// LCG03 + LCG04 · the rendered film behind the text: 24 pictures per story
// second, from Blender (production: LCG03 _Group/03_Assembly/Film). The clock
// says which one; two neighbours are blended so slow scrolling stays smooth.
// FilmLoader has the next ones ready before they are needed; phones use every second one.
import { useEffect, useRef } from 'react'
import { subscribeFrame } from '../../core/animation/AnimationManager'
import FilmLoader from '../../core/loading/FilmLoader'
import FrameCache from '../../core/loading/FrameCache'
import { frameCacheBudgetBytes } from '../../core/responsive/DeviceProfile'
import { cappedDPR, fitRect } from '../../core/responsive/ViewportManager'
import { clock, story } from './story/clock'
import { fps, frameUrl, sameShot } from './story/film'
import { placeChoices } from './ui/choices'

const SIZE = { width: 1280, height: 720 }
const TOTAL = Math.round(story.dur * fps)

// Wide screens: the whole picture, the free side cut first. Upright ones: the right part of it, above the text.
const placeOf = (box, phone) => {
  if (!phone) return fitRect(box.width, box.height, SIZE.width, SIZE.height, { fit: 'cover', focal: { x: 0.9, y: 0.5 } })
  const width = box.width / 0.68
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
    const cache = new FrameCache({ label: 'LCG03-film', maxBytes: budget, maxFrames: room })
    let dirty = true
    let shown = false
    let at = -1
    let rect = null
    let dpr = 1
    let speed = 0 // pictures per second
    const loader = new FilmLoader({
      urlFor: frameUrl,
      cache,
      total: TOTAL,
      finest: phone ? 2 : 1,
      reach: phone ? 240 : 480,
      onLoaded: () => { dirty = true },
      onError: (i, error) => console.error(`LCG03 film, picture ${i}:`, error.message),
    })

    const resize = () => {
      const box = canvas.parentElement.getBoundingClientRect()
      dpr = cappedDPR(1.5)
      canvas.width = Math.max(1, Math.round(box.width * dpr))
      canvas.height = Math.max(1, Math.round(box.height * dpr))
      rect = placeOf(box, phone)
      placeChoices(Math.max(0, at), rect)
      dirty = true
    }
    const observer = new ResizeObserver(resize)
    observer.observe(canvas.parentElement)
    resize()

    const paint = (entry, alpha) => {
      ctx.globalAlpha = alpha
      ctx.drawImage(entry.image, rect.x * dpr, rect.y * dpr, rect.width * dpr, rect.height * dpr)
      ctx.globalAlpha = 1
    }
    // On phones the picture ends above the text: its upper and lower edges fade out.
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
      const jumped = at < 0 || Math.abs(moved) > 90
      speed = jumped ? 0 : speed + ((moved * 1000) / Math.max(1, ms) - speed) * Math.min(1, ms / 80)
      if (jumped || base !== Math.floor(at) || loader.stepFor(speed) !== loader.step) loader.aim(exact, speed)
      if (moved) {
        at = exact
        dirty = true
        placeChoices(exact, rect)
      }
      if (!dirty) return
      dirty = false
      // A picture of another shot would tell the wrong story: stay dark until the right one is here.
      const find = (from, way) => {
        for (let i = from; Math.abs(i - from) < 16; i += way) if (cache.has(i)) return sameShot(i, base) ? i : -1
        return -1
      }
      const before = find(base, -1)
      const after = find(base + 1, 1)
      const blend = before >= 0 && after >= 0 && after - before <= 2
      const last = cache.nearest(base)
      let near = before
      if (before < 0 || (after >= 0 && !blend && after - exact < exact - before)) near = after
      if (near < 0 && last >= 0 && sameShot(last, base)) near = last
      ctx.fillStyle = '#020304'
      ctx.fillRect(0, 0, canvas.width, canvas.height)
      if (near < 0) return
      paint(cache.get(near), 1)
      if (blend && exact > before) paint(cache.get(after), (exact - before) / (after - before))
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
