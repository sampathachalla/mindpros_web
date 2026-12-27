// A rendered film that follows the scroll: numbered pictures on a canvas. Two
// neighbours are blended so slow scrolling stays smooth; FilmLoader has the
// next ones ready before they are needed.
//   frameAt(ms)          the picture to show now, with its fraction (called every tick)
//   placeOf(box, i)      { x, y, width, height } of the picture in the stage
//   sameShot(a, b)       false where the film cuts: pictures of two shots are never mixed
//   fade                 the picture's upper and lower edges run into the background (phones)
//   memory               share (0 to 1) of the picture memory, where several films stand on one page
//   onPlace(rect)        where the picture stands, for text that stands on it
//   transparent          pictures with transparency, drawn straight on the page (no background)
// The functions must keep their identity between renders.
import { useEffect, useRef } from 'react'
import { subscribeFrame } from '../animation/AnimationManager'
import FilmLoader from '../loading/FilmLoader'
import FrameCache from '../loading/FrameCache'
import { frameCacheBudgetBytes } from '../responsive/DeviceProfile'
import { cappedDPR } from '../responsive/ViewportManager'

const always = () => true

export default function ScrollFilm({ label, size, total, urlFor, frameAt, placeOf, sameShot = always, background = '#020304', fade = false, finest = 1, memory = 1, transparent = false, onPlace, onReady }) {
  const ref = useRef(null)

  useEffect(() => {
    const canvas = ref.current
    const ctx = canvas.getContext('2d', { alpha: transparent })
    const budget = frameCacheBudgetBytes() * memory
    const room = Math.max(12, Math.floor(budget / (size.width * size.height * 4)))
    const cache = new FrameCache({ label, maxBytes: budget, maxFrames: room })
    let dirty = true
    let shown = false
    let at = -1
    let box = null
    let rect = null
    let dpr = 1
    let speed = 0 // pictures per second
    const loader = new FilmLoader({
      urlFor,
      cache,
      total,
      finest,
      reach: finest > 1 ? 240 : 480,
      onLoaded: () => { dirty = true },
      onError: (i, error) => console.error(`${label}, picture ${i}:`, error.message),
    })

    const place = () => {
      rect = placeOf(box, Math.max(0, at))
      onPlace?.(rect)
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
    const edge = (y, height, from, to) => {
      const strip = ctx.createLinearGradient(0, y * dpr, 0, (y + height) * dpr)
      strip.addColorStop(from, background)
      strip.addColorStop(to, `${background}00`)
      ctx.fillStyle = strip
      ctx.fillRect(0, y * dpr, canvas.width, height * dpr)
    }

    const off = subscribeFrame((_, ms) => {
      const exact = Math.min(total - 1, Math.max(0, frameAt(ms)))
      const base = Math.floor(exact)
      const moved = exact - at
      const jumped = at < 0 || Math.abs(moved) > 90
      speed = jumped ? 0 : speed + ((moved * 1000) / Math.max(1, ms) - speed) * Math.min(1, ms / 80)
      if (jumped || base !== Math.floor(at) || loader.stepFor(speed) !== loader.step) loader.aim(exact, speed)
      if (moved) {
        at = exact
        place()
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
      if (transparent) ctx.clearRect(0, 0, canvas.width, canvas.height)
      else {
        ctx.fillStyle = background
        ctx.fillRect(0, 0, canvas.width, canvas.height)
      }
      if (near < 0) return
      const mixAt = blend && exact > before ? (exact - before) / (after - before) : 0
      if (transparent && mixAt) {
        // Added together, the two weighted pictures give an exact blend, see-through parts included.
        ctx.globalCompositeOperation = 'lighter'
        paint(cache.get(near), 1 - mixAt)
        paint(cache.get(after), mixAt)
        ctx.globalCompositeOperation = 'source-over'
      } else {
        paint(cache.get(near), 1)
        if (mixAt) paint(cache.get(after), mixAt)
      }
      if (fade) {
        edge(rect.y - 1, rect.height * 0.12, 0, 1)
        edge(rect.y + rect.height * 0.8, rect.height * 0.2 + 1, 1, 0)
      }
      if (!shown) {
        shown = true
        onReady?.()
      }
    })

    return () => {
      off()
      observer.disconnect()
      loader.dispose()
      cache.dispose()
    }
  }, [label, size, total, urlFor, frameAt, placeOf, sameShot, background, fade, finest, memory, transparent, onPlace, onReady])

  return <canvas ref={ref} style={{ display: 'block', width: '100%', height: '100%' }} />
}
