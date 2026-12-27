// LCG05 · the five products as a rendered film (P04-C02), 124 pictures each.
// Only the product's parts are rendered, on a transparent background, so the
// story stands straight on the page, before the product's own blurred room
// (rooms_v001), the same as on the desk monitor (Scene00000). The scroll
// plays the product's story; between two products the picture fades out and
// the next one fades in.
// Without a pin (phones, short screens) a product's story plays once by itself;
// paused or with reduced motion its last picture stands still.
// Pictures from Blender: production LCG05 P04-C02, 07_Blender/Scripts/film05.py (bare).
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import ScrollFilm from '../../core/rendering/ScrollFilm'
import { fitRect } from '../../core/responsive/ViewportManager'
import { onProgress } from '../../core/scrolling/ScrollManager'
import { PRODUCTS } from './products'
import { getProductState } from './productState'

const SIZE = { width: 1280, height: 720 }
const PER_PRODUCT = 124
const TOTAL = PRODUCTS.length * PER_PRODUCT
const LAST = PER_PRODUCT - 1
const EDGE = 0.07 // share of a product's scroll used to fade in, and again to fade out
const FPS = 15
const LOOP = PER_PRODUCT / FPS + 1.5 // the story, then its last picture a moment, then again
const BASE = `${import.meta.env.BASE_URL}cinematic/LCG05/P04-C02/film_v002/`
const roomUrl = (k) => `${import.meta.env.BASE_URL}cinematic/LCG05/P04-C02/rooms_v001/${PRODUCTS[k].id}.webp`
const urlFor = (i) => `${BASE}f_${String(i).padStart(5, '0')}.webp`
const sameShot = (a, b) => Math.floor(a / PER_PRODUCT) === Math.floor(b / PER_PRODUCT)
// The copy stands on the left, so that side is cut first where the picture does not fit.
const placeOf = (box) => fitRect(box.width, box.height, SIZE.width, SIZE.height, { fit: 'cover', focal: { x: 0.9, y: 0.5 } })
// Alone in its own box: the right part of the picture, where the story stands.
const placeAlone = (box) => {
  const k = Math.max(box.width / (SIZE.width * 0.74), box.height / SIZE.height)
  const height = SIZE.height * k
  return { x: box.width - SIZE.width * k, y: (box.height - height) / 2, width: SIZE.width * k, height }
}
const ease = (x) => x * x * (3 - 2 * x)

export default function ProductFilm({ sceneId, index, alone = false, still = false }) {
  const root = useRef(null)
  const veil = useRef(null)
  const room = useRef(null) // the product's own room behind it, as on the desk monitor (Scene00000)
  const [near, setNear] = useState(false) // close enough to load pictures; far away they are released
  const goal = useRef(index) // the scroll, in products (2.5 = halfway through the third)
  const shown = useRef(-1)
  const looping = useRef(0) // seconds into the story while Explore details is open

  useEffect(() => {
    const load = new IntersectionObserver(([entry]) => setNear(entry.isIntersecting), { rootMargin: '150% 0px' })
    load.observe(root.current)
    return () => load.disconnect()
  }, [])

  // The scroll moves the film, except while Explore details (P04-C04) is open.
  useEffect(() => (alone ? undefined : onProgress(sceneId, (p) => {
    if (getProductState().details === null) goal.current = Math.min(PRODUCTS.length - 1e-4, p * PRODUCTS.length)
  })), [alone, sceneId])

  // After a jump to another product without a scroll, show that product's story.
  useEffect(() => {
    if (alone) return
    if (Math.floor(goal.current) !== index) goal.current = index + 0.5
  }, [alone, index])

  // Alone: each product's story from its beginning.
  const clock = useRef(0)
  useEffect(() => { clock.current = 0 }, [index])

  // The product and the pause are read through refs: frameAt keeps its identity, as a
  // new one would make ScrollFilm drop every loaded picture and load them all again.
  const now = useRef({ index, still })
  useEffect(() => { now.current = { index, still } }, [index, still])

  // The film follows the scroll with a little weight; a jump to another product cuts.
  // It aims at a whole picture, so it comes to rest on one picture: resting between
  // two, where the camera moves fast, would show both at once (a double image).
  const frameAt = useMemo(() => (ms) => {
    const { index, still } = now.current
    const open = alone ? null : getProductState().details
    const product = alone ? index : open ?? Math.floor(goal.current)
    if (room.current && room.current.dataset.product !== String(product)) {
      room.current.dataset.product = String(product)
      room.current.style.backgroundImage = `url(${roomUrl(product)})`
    }
    if (alone) {
      if (!still && root.current.getBoundingClientRect().top < window.innerHeight * 0.6) clock.current += Math.min(100, ms) / 1000
      return index * PER_PRODUCT + (still && !clock.current ? LAST : Math.min(LAST, Math.round(clock.current * FPS)))
    }
    // Explore details (P04-C04) open: that product's story plays by itself, over and over.
    if (open !== null) {
      if (veil.current && veil.current.style.opacity !== '1') veil.current.style.opacity = '1'
      if (still) return open * PER_PRODUCT + LAST
      looping.current = (looping.current + Math.min(100, ms) / 1000) % LOOP
      shown.current = open * PER_PRODUCT + Math.min(LAST, Math.round(looping.current * FPS))
      return shown.current
    }
    looping.current = 0
    const k = Math.floor(goal.current)
    const u = goal.current - k
    const opacity = String(Math.round(ease(Math.min(1, u / EDGE, (1 - u) / EDGE)) * 1000) / 1000)
    if (veil.current && veil.current.style.opacity !== opacity) veil.current.style.opacity = opacity
    const target = k * PER_PRODUCT + Math.round(Math.min(1, Math.max(0, (u - EDGE) / (1 - 2 * EDGE))) * LAST)
    const gap = Math.abs(target - shown.current)
    if (shown.current < 0 || gap < 0.02 || Math.floor(target / PER_PRODUCT) !== Math.floor(shown.current / PER_PRODUCT)) shown.current = target
    else shown.current += (target - shown.current) * (1 - Math.exp(-Math.min(100, ms) * 0.009))
    return shown.current
  }, [alone])

  const [ready, setReady] = useState(false)
  const onReady = useCallback(() => setReady(true), [])

  return (
    <div ref={root} aria-hidden="true" style={{ position: 'absolute', inset: 0, opacity: near && ready ? 1 : 0, transition: 'opacity 0.5s ease' }}>
      <div ref={veil} style={{ position: 'absolute', inset: 0 }}>
        {near && <div ref={room} style={{ position: 'absolute', inset: 0, backgroundSize: 'cover', backgroundPosition: alone ? '100% 50%' : '90% 50%' }} />}
        {near && (
          <div style={{ position: 'absolute', inset: 0 }}>
            <ScrollFilm label="LCG05 film" size={SIZE} total={TOTAL} urlFor={urlFor} frameAt={frameAt} placeOf={alone ? placeAlone : placeOf} sameShot={sameShot} transparent onReady={onReady} />
          </div>
        )}
      </div>
    </div>
  )
}
