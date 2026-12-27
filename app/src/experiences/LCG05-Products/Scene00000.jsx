// LCG05 · Scene00000, the products' opening on the main desk monitor, on
// whenever that monitor is in the picture: the five product films play one after
// another in an endless carousel, each sliding out to the left as the next one comes
// in, with the product's name and tagline. Behind each one is a room of its own
// (rooms_v001, scene00000_rooms.py). A click on the monitor moves in to it,
// and on the way it fades into the products opening (P04-C01).
// Pictures: the P04-C02 product films (film_v002, transparent), every second
// picture. Only the next AHEAD of them are kept: all five films would fill 1 GB.
import { useEffect, useRef, useState } from 'react'
import { loadImage, releaseImage } from '../../core/loading/AssetLoader'
import { prefersReducedMotion } from '../../core/animation/GSAPController'
import { PRODUCTS } from './products'
import styles from './scene00000.module.css'

const W = 1024
const H = 576
const PER_PRODUCT = 124 // pictures per product in the film
const STEP = 2 // every second picture
const FRAMES = PER_PRODUCT / STEP
const FPS = 15
const TOTAL = PRODUCTS.length * FRAMES
const AHEAD = 16 // pictures kept ready, about one second
const SLOT = 5 // seconds per product
const SLIDE = 0.6 // seconds of the slide into the next product, at the end of a slot
const BASE = `${import.meta.env.BASE_URL}cinematic/LCG05/P04-C02/`
const frameUrl = (n) => `${BASE}film_v002/f_${String(n * STEP).padStart(5, '0')}.webp`
const roomUrl = (k) => `${BASE}rooms_v001/${PRODUCTS[k].id}.webp`

// In the films the products stand right of the middle and the camera moves. Where their
// middle is: [picture of the product, share of the width]; the film is moved by the rest.
// `floor` is where they stand (share of the height), `settled` the picture from which they
// stand there: before it the camera is close and there is no reflection. `soft`: pixels
// over which the right edge of the film fades, wide where it cuts through something.
const LAYOUT = [
  { middle: [[0, 0.655], [61, 0.622]], floor: 0.742, settled: 0 },
  { middle: [[0, 0.59], [15, 0.58], [34, 0.5], [41, 0.5], [50, 0.676]], floor: 0.636, settled: 50, soft: 68 },
  { middle: [[0, 0.636]], floor: 0.728, settled: 0 },
  { middle: [[0, 0.666], [61, 0.634]], floor: 0.746, settled: 0 },
  { middle: [[0, 0.679], [61, 0.657]], floor: 0.736, settled: 0 },
]
const SIZE = 0.88 // of the film: room for the text above
const FLOOR = 0.81 // share of the height at which every product stands
const SHINE = 0.2 // strength of the reflection in the floor
const DRIFT = 0.05 // how much closer the room comes while its product is on
const ease = (x) => x * x * (3 - 2 * x)

function middleOf(k, j) {
  const keys = LAYOUT[k].middle
  const i = keys.findIndex(([at]) => at >= j)
  if (i <= 0) return keys.at(i)[1]
  const [a, b] = [keys[i - 1], keys[i]]
  return a[1] + (b[1] - a[1]) * ease((j - a[0]) / (b[0] - a[0]))
}

// When the carousel started: every monitor that shows it (desk, LCG07) is at the same product.
let epoch = 0

const layer = () => Object.assign(document.createElement('canvas'), { width: W, height: H }).getContext('2d')

export default function Scene00000({ on = false }) {
  const canvas = useRef(null)
  const [index, setIndex] = useState(0)

  useEffect(() => {
    if (!on) return undefined
    const controller = new AbortController()
    const still = prefersReducedMotion()
    const frames = new Map() // picture -> image, null while it loads or when it is missing
    // Loads the wanted pictures and lets go of the others, except the one on the screen.
    const keep = (wanted, showing) => {
      for (const n of wanted) {
        if (frames.has(n)) continue
        frames.set(n, null)
        loadImage(frameUrl(n), { signal: controller.signal }).then(({ image }) => {
          if (controller.signal.aborted || !frames.has(n)) releaseImage(image)
          else frames.set(n, image)
        }).catch(() => {}) // a missing picture only leaves that picture out
      }
      for (const [n, image] of frames) {
        if (wanted.includes(n) || n === showing) continue
        releaseImage(image)
        frames.delete(n)
      }
    }

    const rooms = []
    PRODUCTS.forEach((_, k) => {
      loadImage(roomUrl(k), { signal: controller.signal }).then(({ image }) => {
        if (controller.signal.aborted) releaseImage(image)
        else rooms[k] = image
      }).catch(() => {}) // without its room a product stands before the dark screen
    })

    const ctx = canvas.current.getContext('2d')
    const film = layer()
    const mirror = layer()
    const drawRoom = (k, local, opacity) => {
      if (!rooms[k]) return
      const size = 1 + (still ? 0 : (DRIFT * local) / SLOT)
      ctx.globalAlpha = opacity
      ctx.drawImage(rooms[k], (W * (1 - size)) / 2, (H * (1 - size)) / 2, W * size, H * size)
      ctx.globalAlpha = 1
    }
    // One product, moved to the middle, over its reflection. `aside`: the slide.
    const drawProduct = (image, k, j, aside) => {
      const { floor, settled, soft = 16 } = LAYOUT[k]
      const x = (0.5 - middleOf(k, j) * SIZE) * W
      const y = (FLOOR - floor * SIZE) * H
      film.globalCompositeOperation = 'source-over'
      film.clearRect(0, 0, W, H)
      film.drawImage(image, x, y, W * SIZE, H * SIZE)
      const right = x + W * SIZE
      if (right < W) { // the edge of the film lies inside the screen: soften it
        const edge = film.createLinearGradient(right - soft, 0, right, 0)
        edge.addColorStop(0, '#000')
        edge.addColorStop(1, 'transparent')
        film.globalCompositeOperation = 'destination-in'
        film.fillStyle = edge
        film.fillRect(0, 0, W, H)
      }
      const ground = FLOOR * H
      const shine = SHINE * (settled ? ease(Math.min(1, Math.max(0, (j - settled) / 8))) : 1)
      if (shine > 0) {
        mirror.globalCompositeOperation = 'source-over'
        mirror.clearRect(0, 0, W, H)
        mirror.save()
        mirror.translate(0, 2 * ground - 8)
        mirror.scale(1, -1)
        mirror.drawImage(film.canvas, 0, 0)
        mirror.restore()
        const fade = mirror.createLinearGradient(0, ground, 0, ground + 0.26 * H)
        fade.addColorStop(0, `rgb(0 0 0 / ${shine})`)
        fade.addColorStop(1, 'transparent')
        mirror.globalCompositeOperation = 'destination-in'
        mirror.fillStyle = fade
        mirror.fillRect(0, 0, W, H)
        ctx.drawImage(mirror.canvas, aside, 0)
      }
      ctx.drawImage(film.canvas, aside, 0)
    }
    let last = -1 // the picture on the screen
    let raf = 0
    let shown = -1
    const tick = (now) => {
      raf = requestAnimationFrame(tick)
      if (!epoch) { // the film starts with its first picture
        const opening = still ? FRAMES - 1 : 0
        keep(still ? [opening] : Array.from({ length: AHEAD }, (_, i) => i), opening)
        if (!frames.get(opening)) {
          drawRoom(0, 0, 1)
          return
        }
        epoch = now
      }
      const t = Math.max(0, now - epoch) / 1000
      const k = Math.floor(t / SLOT) % PRODUCTS.length
      const local = t % SLOT
      const nextK = (k + 1) % PRODUCTS.length
      if (k !== shown) { shown = k; setIndex(k) }
      const j = still ? FRAMES - 1 : Math.min(FRAMES - 1, Math.floor(local * FPS))
      const slide = still ? 0 : ease(Math.max(0, (local - (SLOT - SLIDE)) / SLIDE))
      const n = k * FRAMES + j
      const next = nextK * FRAMES + (still ? FRAMES - 1 : 0)
      if (frames.get(n)) last = n
      keep(still ? [n, next] : Array.from({ length: AHEAD }, (_, i) => (n + i) % TOTAL), last)
      ctx.clearRect(0, 0, W, H)
      drawRoom(k, local, 1)
      if (slide > 0) drawRoom(nextK, 0, slide)
      const a = frames.get(last)
      if (a) drawProduct(a, Math.floor(last / FRAMES), last % FRAMES, -slide * W)
      const b = slide > 0 && frames.get(next)
      if (b) drawProduct(b, nextK, next % FRAMES, (1 - slide) * W)
    }
    raf = requestAnimationFrame(tick)
    return () => {
      controller.abort()
      cancelAnimationFrame(raf)
      frames.forEach((image) => releaseImage(image))
      rooms.forEach((image) => releaseImage(image))
      setIndex(0)
    }
  }, [on])

  if (!on) return null
  const product = PRODUCTS[index]
  return (
    <div className={styles.screen}>
      <canvas ref={canvas} className={styles.film} width={W} height={H} />
      <p className={styles.title}>Our Products</p>
      <div key={product.id} className={styles.copy}>
        <p className={styles.name}>{product.name}</p>
        <p className={styles.tagline}>{product.tagline}</p>
      </div>
      <ol className={styles.dots}>
        {PRODUCTS.map((p, k) => <li key={p.id} className={k === index ? styles.active : ''} />)}
      </ol>
    </div>
  )
}
