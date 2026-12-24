// LCG09 · the two colours of light, curves, and a helper for things that grow.
import { mix } from '../story/clock'

export const WARM = [1, 0.52, 0.17]
export const COOL = [0.32, 0.55, 1]

// A bow of light between two points, bent upwards by `height`.
export function arc(a, b, height, n = 24) {
  const top = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + height, (a[2] + b[2]) / 2]
  return Array.from({ length: n + 1 }, (_, i) => {
    const k = i / n
    return a.map((v, j) => mix(mix(v, top[j], k), mix(top[j], b[j], k), k))
  })
}

// A smooth line through all points (Catmull-Rom).
export function curve(points, n = 40) {
  const last = points.length - 1
  return Array.from({ length: n + 1 }, (_, s) => {
    const x = (s / n) * last
    const i = Math.min(last - 1, Math.floor(x))
    const k = x - i
    const [a, b, c, d] = [points[Math.max(0, i - 1)], points[i], points[i + 1], points[Math.min(last, i + 2)]]
    return b.map((v, j) => 0.5 * (2 * v + (c[j] - a[j]) * k + (2 * a[j] - 5 * v + 4 * c[j] - d[j]) * k * k + (3 * v - a[j] - 3 * c[j] + d[j]) * k * k * k))
  })
}

// Point k (0 to 1) along a list of points.
export function along(points, k) {
  const x = Math.min(0.9999, Math.max(0, k)) * (points.length - 1)
  const i = Math.floor(x)
  return points[i].map((v, j) => mix(v, points[i + 1][j], x - i))
}

export function grow(object, s) {
  object.visible = s > 0.002
  object.scale.setScalar(Math.max(s, 0.002))
}
