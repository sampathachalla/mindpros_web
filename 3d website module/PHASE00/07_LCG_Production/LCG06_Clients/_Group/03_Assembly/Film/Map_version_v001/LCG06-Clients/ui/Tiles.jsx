// LCG06 · the live logos and names on the glass tiles of the film. The film holds
// only blank tiles, so changing a logo never needs a new render. Every tile
// lights up when the signal reaches it (time `on`, from Blender).
import { useEffect, useRef } from 'react'
import { clock, onStory, ss, story } from '../story/clock'
import { cameraAt, COLORS, logoUrl, signs, tiles } from '../story/film'
import { onPicture } from '../story/picture'
import styles from './clients.module.css'

const W = 488 // a tile face in CSS pixels
const H = 308
// Upper edge, left edge (both per CSS pixel) and upper left corner of each face on the board.
const FACES = tiles.map(({ at: [a, b, , d] }) => [b.map((v, i) => (v - a[i]) / W), d.map((v, i) => (v - a[i]) / H), a])

// How much of a name is left to see: 0 when a nearer tile stands in front of it.
// `quads` are the tiles on the screen: upper left, upper right, lower right, lower left, each [x, y, depth].
function nameSeen(i, quads) {
  const [a, b, , d] = quads[i]
  const { lines, size } = tiles[i]
  const line = ((d[1] - a[1]) * size) / H
  const bottom = (a[1] + b[1]) / 2 + (d[1] - a[1]) * 0.87 + (line * lines.length) / 2
  let seen = 1
  quads.forEach(([l, r], j) => {
    if (j === i || l[2] <= 0 || l[2] >= a[2]) return
    const shared = (Math.min(b[0], r[0]) - Math.max(a[0], l[0])) / (b[0] - a[0])
    seen = Math.min(seen, 1 - ss(0.02, 0.12, shared) * ss(0, 0.3, (bottom - (l[1] + r[1]) / 2) / line))
  })
  return seen
}

export default function Tiles() {
  const faces = useRef([])
  const names = useRef({})

  useEffect(() => {
    let rect = null
    const draw = () => {
      if (!rect?.width) return
      const { T } = clock
      const c = cameraAt(T)
      const row = (r, [x, y, z], place) => c[r] * x + c[r + 1] * y + c[r + 2] * z + (place ? c[r + 3] : 0)
      const onScreen = (p, place) => {
        const w = row(8, p, place)
        return [row(0, p, place) * rect.width + w * rect.x, row(4, p, place) * rect.height + w * rect.y, w]
      }
      const quads = tiles.map(({ at }) => at.map((p) => {
        const [x, y, w] = onScreen(p, true)
        return [x / w, y / w, w]
      }))
      tiles.forEach(({ on }, i) => {
        const el = faces.current[i]
        const lit = ss(on, on + 0.35, T)
        const [right, down, corner] = FACES[i]
        const o = onScreen(corner, true)
        const show = lit > 0.01 && o[2] > 0
        el.style.visibility = show ? 'visible' : 'hidden'
        if (!show) return
        const x = onScreen(right, false)
        const y = onScreen(down, false)
        const w = o[2]
        el.style.opacity = lit
        el.lastElementChild.style.opacity = nameSeen(i, quads)
        el.style.transform = `matrix3d(${x[0] / w},${x[1] / w},0,${x[2] / w},${y[0] / w},${y[1] / w},0,${y[2] / w},0,0,1,0,${o[0] / w},${o[1] / w},0,1)`
      })
      // Names of the four sectors, once the whole network is in the picture.
      const seen = ss(story.stops.All - 0.7, story.stops.All - 0.1, T)
      Object.entries(signs).forEach(([name, p]) => {
        const el = names.current[name]
        const [x, y, w] = onScreen(p, true)
        el.style.opacity = seen
        el.style.transform = `translate(${x / w}px, ${y / w}px) translateY(-100%)`
      })
    }
    const offPicture = onPicture((r) => {
      rect = r
      draw()
    })
    const offStory = onStory(draw)
    return () => {
      offPicture()
      offStory()
    }
  }, [])

  return (
    <div className={styles.tiles}>
      {tiles.map(({ id, file, logo, lines, size }, i) => (
        <div key={id} ref={(el) => { faces.current[i] = el }} className={styles.face} style={{ width: W, height: H }}>
          <img src={logoUrl(file)} width={logo[0]} height={logo[1]} alt="" decoding="async" />
          <p style={{ fontSize: size }}>{lines.map((line) => <span key={line}>{line}</span>)}</p>
        </div>
      ))}
      {Object.keys(signs).map((name) => <p key={name} ref={(el) => { names.current[name] = el }} className={styles.sign} style={{ color: COLORS[name] }}>{name}</p>)}
    </div>
  )
}
