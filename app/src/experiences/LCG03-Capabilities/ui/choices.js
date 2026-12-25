// LCG03 + LCG04 · keeps the buttons of the overviews on their part of the
// picture. The film calls placeChoices when the picture changes; the buttons
// register themselves here. anchors.json comes from Blender: picture -> places.
import { projectAnchor } from '../../../core/responsive/ViewportManager'
import anchors from '../story/anchors.json'
import { fps } from '../story/film'
import { CHOICES } from '../story/keys'

export const buttons = new Map() // shot -> element

export function placeChoices(exact, rect) {
  const base = Math.floor(exact)
  const here = anchors[base]
  if (!here) return
  const next = anchors[base + 1] ?? here
  const T = exact / fps
  const now = CHOICES.find(({ when }) => when.some(({ from, to }) => T > from - 0.5 && T < to + 0.5))
  now?.items.forEach(({ shot }, i) => {
    const el = buttons.get(shot)
    if (!el) return
    const [x, y] = here[i].map((v, k) => v + (next[i][k] - v) * (exact - base))
    const { left, top } = projectAnchor(x, y, rect)
    el.style.left = `${left.toFixed(1)}px`
    el.style.top = `${top.toFixed(1)}px`
  })
}
