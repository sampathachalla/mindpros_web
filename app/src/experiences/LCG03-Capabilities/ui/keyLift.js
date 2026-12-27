// LCG03 · lights and raises the key of the Codex the visitor points at, on the key
// itself or on its name in the text; the name lights up with it.
// The film is made of pictures, so the key is cut out of the picture on screen and
// drawn again a little higher, with light under and around it. keyShapes.json has
// the outside of each key and the camera of each picture (production LCG03
// _Group/03_Assembly/Film/Scripts/keys_web.py).
import { mix } from '../story/clock'
import { KEYS } from '../story/keys'
import { frames, shapes } from '../story/keyShapes.json'

const LIFT = 3.5 // millimetres
const STEP = 2 // the cameras are of every second picture
const middles = shapes.map((points) => [0, 1, 2].map((c) => points.reduce((sum, p) => sum + p[c], 0) / points.length))
const amount = KEYS.map(() => 0) // 0 down, 1 raised
const listeners = new Set()
let pointed = -1

export const pointedKey = () => pointed
export function pointAt(i) {
  if (i === pointed) return
  pointed = i
  listeners.forEach((fn) => fn())
}
export function onPoint(fn) {
  listeners.add(fn)
  return () => listeners.delete(fn)
}

// Call every frame; true while a key is moving.
export function moveKeys(ms) {
  let moving = false
  amount.forEach((v, i) => {
    const goal = i === pointed ? 1 : 0
    if (v === goal) return
    const next = mix(v, goal, 1 - Math.exp(-Math.min(100, ms) * 0.012))
    amount[i] = Math.abs(goal - next) < 0.004 ? goal : next
    moving = true
  })
  return moving
}

function cameraAt(picture) {
  const base = Math.floor(picture / STEP) * STEP
  const a = frames[base]
  const b = frames[base + STEP] ?? a
  return a && a.map((v, n) => mix(v, b[n], (picture - base) / STEP))
}

const project = (m, [x, y, z]) => {
  const row = (r) => m[r] * x + m[r + 1] * y + m[r + 2] * z + m[r + 3]
  return [row(0) / row(8), row(4) / row(8), row(8)] // the last one is the distance
}

// The outline around projected points (convex hull).
function outline(points) {
  const sorted = points.toSorted((p, q) => p[0] - q[0] || p[1] - q[1])
  const half = (list) => {
    const line = []
    for (const p of list) {
      while (line.length > 1) {
        const [a, b] = line.slice(-2)
        if ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) > 0) break
        line.pop()
      }
      line.push(p)
    }
    return line.slice(0, -1)
  }
  return [...half(sorted), ...half(sorted.toReversed())]
}

// The keys in a picture, the farthest first; none while the names are not on screen.
// picture: the one on screen, rect: its place in canvas pixels.
function keysIn(picture, rect) {
  const m = cameraAt(picture)
  if (!m) return []
  const up = (i, [x, y, z], more = 0) => project(m, [x, y, z + m[12 + i] + more])
  const pixels = ([x, y]) => [rect.x + x * rect.width, rect.y + y * rect.height]
  return shapes.map((points, i) => {
    const path = new Path2D()
    outline(points.map((p) => pixels(up(i, p)))).forEach(([x, y], n) => (n ? path.lineTo(x, y) : path.moveTo(x, y)))
    path.closePath()
    return { i, path, far: up(i, middles[i])[2], middle: (more) => pixels(up(i, middles[i], more)) }
  }).sort((a, b) => b.far - a.far)
}

// The key at a point of the canvas, or -1.
export const keyAt = (ctx, picture, rect, x, y) => keysIn(picture, rect).findLast(({ path }) => ctx.isPointInPath(path, x, y))?.i ?? -1

// paint(): draws the picture again.
export function drawKeys(ctx, picture, rect, paint) {
  if (!amount.some((v) => v > 0)) return
  const keys = keysIn(picture, rect)
  keys.forEach(({ i, path, middle }, order) => {
    const k = amount[i]
    if (!k) return
    // Keys nearer to the camera stay in front.
    const behindOthers = () => keys.slice(order + 1).forEach((other) => {
      const around = new Path2D()
      around.rect(-1e4, -1e4, 3e4, 3e4)
      around.addPath(other.path)
      ctx.clip(around, 'evenodd')
    })
    const from = middle(0)
    const to = middle(LIFT * k)
    ctx.save()
    behindOthers()
    ctx.shadowColor = `rgb(56 189 248 / ${k})`
    ctx.shadowBlur = rect.width * 0.022 * k
    ctx.fillStyle = `rgb(186 240 255 / ${k})`
    ctx.fill(path)
    ctx.shadowColor = 'transparent'
    ctx.translate(to[0] - from[0], to[1] - from[1])
    behindOthers()
    ctx.clip(path)
    paint()
    ctx.fillStyle = `rgb(125 211 252 / ${0.2 * k})`
    ctx.fill(path)
    ctx.strokeStyle = `rgb(125 211 252 / ${0.9 * k})`
    ctx.lineWidth = rect.width * 0.0025
    ctx.stroke(path)
    ctx.restore()
  })
}
