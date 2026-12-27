// LCG09 · the rendered film behind the text. The clock says which picture; two
// neighbours are blended so slow scrolling stays smooth. At the form, small
// pictures of the press answer the fields.
import { useEffect, useRef } from 'react'
import { subscribeFrame } from '../../core/animation/AnimationManager'
import FrameCache from '../../core/loading/FrameCache'
import FramePreloader from '../../core/loading/PreloadManager'
import { frameCacheBudgetBytes } from '../../core/responsive/DeviceProfile'
import { cappedDPR } from '../../core/responsive/ViewportManager'
import { clock, FORM_AT, story } from './story/clock'
import FIELDS from './story/fields.json'
import { CLIP, clipUrl, FIELD, fieldUrl, fps, frameUrl, MAP, OPENING, openingLight, placeOf, RING, ringUrl, SIZE, SKIP, skipUrl } from './story/film'
import { form } from './story/form'
import { film, setPicture } from './story/picture'

const TOTAL = Math.round(story.dur * fps)

const load = (url) => {
  const image = new Image()
  image.src = url
  return image
}
const isReady = (image) => image?.complete && image.naturalWidth > 0
const list = (count, url) => Array.from({ length: count }, (_, i) => url(i))

export default function Film({ phone, onReady }) {
  const ref = useRef(null)

  useEffect(() => {
    const canvas = ref.current
    const ctx = canvas.getContext('2d', { alpha: false })
    const budget = frameCacheBudgetBytes()
    const room = Math.max(12, Math.floor(budget / (SIZE.width * SIZE.height * 4)))
    const cache = new FrameCache({ label: 'LCG09-film', maxBytes: budget, maxFrames: room })
    const extra = {} // clip and field pictures, loaded when they are near
    const answers = {} // how far each field's mechanism has come, 0 to 1
    let dirty = true
    let shown = false
    let at = -1
    let lit = null // how far the keys are lit in the opening, null outside it
    let ring = 0 // how far the last ring on the map has run out, 0 to 1
    let way = 1
    let box = null
    let rect = null
    let dpr = 1
    let clip = null
    const preloader = new FramePreloader({
      urlFor: frameUrl,
      cache,
      total: TOTAL,
      ahead: Math.min(30, Math.floor(room * 0.6)),
      behind: Math.min(8, Math.floor(room * 0.2)),
      concurrency: 6,
      onLoaded: () => { dirty = true },
      onError: (i, error) => console.error(`LCG09 film, picture ${i}:`, error.message),
    })

    const place = () => {
      const T = clip ? 25 + 3 * clip.u : clock.T
      const next = placeOf(box, phone, T)
      if (rect && ['x', 'y', 'width', 'height'].every((k) => Math.abs(next[k] - rect[k]) < 0.01)) return
      rect = next
      setPicture(rect)
      dirty = true
    }
    const resize = () => {
      box = canvas.parentElement.getBoundingClientRect()
      dpr = cappedDPR(1.5)
      canvas.width = Math.max(1, Math.round(box.width * dpr))
      canvas.height = Math.max(1, Math.round(box.height * dpr))
      rect = null
      place()
    }
    const observer = new ResizeObserver(resize)
    observer.observe(canvas.parentElement)
    resize()

    const paint = (image, alpha = 1, part = [0, 0, 1, 1]) => {
      ctx.globalAlpha = alpha
      ctx.drawImage(image, (rect.x + part[0] * rect.width) * dpr, (rect.y + part[1] * rect.height) * dpr, part[2] * rect.width * dpr, part[3] * rect.height * dpr)
      ctx.globalAlpha = 1
    }
    // On phones the picture ends above the text: its lower edge fades out.
    const fade = () => {
      if (!phone) return
      const y = rect.y + rect.height * 0.8
      const height = rect.height * 0.2 + 1
      const strip = ctx.createLinearGradient(0, y * dpr, 0, (y + height) * dpr)
      strip.addColorStop(0, 'rgb(1 2 3 / 0)')
      strip.addColorStop(1, 'rgb(1 2 3 / 1)')
      ctx.fillStyle = strip
      ctx.fillRect(0, y * dpr, canvas.width, height * dpr)
    }
    const want = (key, count, url) => { extra[key] ??= list(count, url).map(load) }
    const wantClips = () => [2, 3, 4].forEach((n) => want(`F${n}`, CLIP, (i) => clipUrl(n, i)))

    film.clip = (n, onEnd) => {
      wantClips()
      clip = { n, u: 0, waited: 0, onEnd, done: false, from: 0 }
    }

    const stepClip = (ms) => {
      if (!extra[`F${clip.n}`].every(isReady) && clip.waited < 1500) {
        clip.waited += ms
        return
      }
      clip.u = Math.min(1, clip.u + ms / 950)
      place()
      if (clip.u < 1) return
      Object.assign(clip, { done: true, waited: 0, from: clock.T })
      clip.onEnd()
    }

    const paintClip = (base, ms) => {
      const images = extra[`F${clip.n}`]
      const i = clip.u * CLIP - 1 // -1 is the whole keyboard
      const low = Math.floor(i)
      const whole = !clip.done && cache.get(base)?.image
      const [a, b] = [images[Math.max(0, low)], images[Math.min(CLIP - 1, low + 1)]]
      if (isReady(a)) paint(a)
      if (low >= 0 && isReady(b)) paint(b, i - low)
      // The first pictures melt out of the whole keyboard.
      if (whole && i < 4) paint(whole, 1 - (i + 1) / 5)
      fade()
      // The last picture stays until the story has arrived and its own picture is there.
      if (!clip.done) return
      clip.waited += ms
      if ((clock.T !== clip.from && cache.has(base)) || clip.waited > 1500) clip = null
    }

    const stepAnswers = (ms) => {
      for (const name of Object.keys(FIELDS)) {
        want(name, FIELD, (i) => fieldUrl(name, i))
        const goal = form.filled[name] && clock.T <= FORM_AT + 0.02 ? 1 : 0
        const now = answers[name] ?? 0
        if (now === goal) continue
        // Before the sheet is folded the mechanisms go home quickly.
        answers[name] = goal > now ? Math.min(goal, now + ms / 900) : Math.max(goal, now - ms / 220)
        dirty = true
      }
      want('skip', SKIP[1] - SKIP[0], (i) => skipUrl(SKIP[0] + i))
    }

    const off = subscribeFrame((_, passed) => {
      const ms = Math.min(100, passed)
      // A hold stands on one whole picture: a mix of two would look double.
      const hold = story.holds.find(([T]) => Math.abs(T - clock.T) < 0.01)
      let exact = Math.min(TOTAL - 1, hold ? Math.round(hold[0] * fps) : clock.T * fps)
      const light = exact > OPENING[0] && exact < OPENING[1] ? openingLight(clock.T) : null
      if (light !== null) exact = OPENING[light < 1 ? 0 : 1]
      if (light !== lit) dirty = true
      lit = light
      if (clock.T > 0 && clock.T < 12) want('opening', 2, (i) => frameUrl(OPENING[i]))
      const base = Math.floor(exact)
      if (exact !== at) {
        if (at >= 0) way = exact > at ? 1 : -1
        if (at < 0 || base !== Math.floor(at)) preloader.request(base, way)
        at = exact
        dirty = true
        place()
        if (shown && clock.T > 2) wantClips()
      }
      if (Math.abs(clock.T - MAP) < 4) want('ring', RING, ringUrl)
      const onMap = base === MAP * fps && extra.ring.every(isReady)
      if (clock.T < MAP && !hold) ring = 0
      else if (clock.T > MAP && !hold) ring = 1 // on the way back it is over already
      else if (onMap && ring < 1) {
        ring = Math.min(1, ring + (ms / 1000) * (fps / RING))
        dirty = true
      }
      if (clip && !clip.done) stepClip(ms)
      if (clock.T > 55 && clock.T < 59) stepAnswers(ms)
      if (!dirty && !clip) return
      dirty = false
      const near = cache.nearest(base)
      const opening = lit !== null && !clip && extra.opening.every(isReady)
      // After a jump the old picture stays until the new one has arrived.
      if (!clip && !opening && (near < 0 || Math.abs(near - base) > 24)) return
      ctx.fillStyle = '#010203'
      ctx.fillRect(0, 0, canvas.width, canvas.height)
      if (clip) {
        dirty = true
        paintClip(base, ms)
        return
      }
      const left = !form.drafted && clock.T > FORM_AT + 0.02 && base < SKIP[1] && extra.skip?.[Math.max(0, base - SKIP[0])]
      if (opening) {
        paint(extra.opening[0])
        if (lit > 0) paint(extra.opening[1], lit)
      } else if (isReady(left)) paint(left)
      else {
        paint(cache.get(near).image)
        if (onMap) {
          const i = ring * RING - 1 // -1 is the film's own picture
          const low = Math.floor(i)
          if (low >= 0) paint(extra.ring[low])
          if (i > low) paint(extra.ring[low + 1], i - low)
        }
        if (near === base && cache.has(base + 1) && exact > base) paint(cache.get(base + 1).image, exact - base)
      }
      if (clock.T > 56.8 && clock.T < 57.4) {
        for (const [name, part] of Object.entries(FIELDS)) {
          const k = answers[name] ?? 0
          const image = extra[name]?.[Math.round(k * (FIELD - 1))]
          if (k > 0 && isReady(image)) paint(image, 1, part)
        }
      }
      fade()
      if (!shown) {
        shown = true
        onReady()
      }
    })

    return () => {
      off()
      film.clip = null
      observer.disconnect()
      preloader.dispose()
      cache.dispose()
    }
  }, [phone, onReady])

  return <canvas ref={ref} style={{ display: 'block', width: '100%', height: '100%' }} />
}
