// LCG03 + LCG04 · keeps the buttons of the overviews on their 3D parts. The
// world calls placeChoices once per frame; the buttons register themselves here.
import { CHOICES } from '../story/keys'

export const buttons = new Map() // shot -> element

const times = (m, [x, y, z, w]) => [0, 1, 2, 3].map((r) => m[r] * x + m[r + 4] * y + m[r + 8] * z + m[r + 12] * w)

export function placeChoices(T, camera, size) {
  for (const { when, items } of CHOICES) {
    if (!when.some(({ from, to }) => T > from - 0.5 && T < to + 0.5)) continue
    for (const { shot, at } of items) {
      const el = buttons.get(shot)
      if (!el) continue
      const [x, y, , w] = times(camera.projectionMatrix.elements, times(camera.matrixWorldInverse.elements, [...at, 1]))
      el.style.left = `${(((x / w) * 0.5 + 0.5) * size.width).toFixed(1)}px`
      el.style.top = `${((0.5 - (y / w) * 0.5) * size.height).toFixed(1)}px`
    }
  }
}
