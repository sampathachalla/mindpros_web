// LCG07 · The controller board behind the glass (MON-06), as plain data in the
// board's own coordinates: 1.8 x 3.2, centred on 0, 0. The hardware itself is
// in parts.jsx; check_parts.py (production) uses the same places.
import { BufferGeometry, Float32BufferAttribute } from 'three'

export const PLACES = {
  processor: [0, 0.35],
  modules: [[-0.17, -0.14], [0.17, -0.14], [-0.17, -0.48], [0.17, -0.48]],
  nodes: [[0, -0.76], [0, -0.97], [0, -1.18], [0, -1.39]],
}

// The gold route from the display connector to the processor.
export const SIGNAL = [[0, 1.5], [0, 1.3], [0.1, 1.2], [0.1, 0.9], [0, 0.8], [0, 0.57]]

// Quiet traces: along both sides, with one step in towards the middle.
export const TRACES = [-1, 1].flatMap((side) => Array.from({ length: 9 }, (_, i) => {
  const x = side * (0.76 - i * 0.026)
  const inside = x - side * 0.14
  const turn = 0.9 - i * 0.24
  return [[x, 1.5 - i * 0.05], [x, turn], [inside, turn - 0.14], [inside, turn - 0.5], [x, turn - 0.64], [x, -1.5 + i * 0.03]]
}))

// The same "random" numbers on every visit.
export function seeded(seed) {
  let s = seed
  return () => {
    s = (s * 16807) % 2147483647
    return s / 2147483647
  }
}

// Flat strips along lines of points, cut into short pieces, so drawing only
// the first part of the geometry draws the first part of the line.
export function ribbon(lines, width) {
  const position = []
  const index = []
  const half = width / 2
  for (const line of lines) {
    for (let i = 1; i < line.length; i += 1) {
      const [x0, y0] = line[i - 1]
      const [x1, y1] = line[i]
      const length = Math.hypot(x1 - x0, y1 - y0)
      const ux = (x1 - x0) / length
      const uy = (y1 - y0) / length
      const pieces = Math.max(1, Math.ceil(length / 0.02))
      for (let k = 0; k < pieces; k += 1) {
        // The ends reach half a width further, which closes the corners.
        const a = (length * k) / pieces - (k === 0 ? half : 0)
        const b = (length * (k + 1)) / pieces + (k === pieces - 1 ? half : 0)
        const n = position.length / 3
        for (const [along, side] of [[a, -half], [b, -half], [b, half], [a, half]]) {
          position.push(x0 + ux * along - uy * side, y0 + uy * along + ux * side, 0)
        }
        index.push(n, n + 1, n + 2, n, n + 2, n + 3)
      }
    }
  }
  const geometry = new BufferGeometry()
  geometry.setAttribute('position', new Float32BufferAttribute(position, 3))
  geometry.setAttribute('normal', new Float32BufferAttribute(position.map((_, i) => (i % 3 === 2 ? 1 : 0)), 3))
  geometry.setIndex(index)
  return geometry
}
