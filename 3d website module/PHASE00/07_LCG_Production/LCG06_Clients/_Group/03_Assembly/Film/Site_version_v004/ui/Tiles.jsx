// LCG06 · the live logos and names on the glass tiles of the film. The film holds
// only blank tiles, so changing a logo never needs a new render. shots.json says
// for every picture which tiles can be read, how clearly, and where they stand:
// [tile, logo %, name %, upper left x y, upper right x y w, lower left x y w],
// in ten-thousandths of the picture, x and y multiplied by the depth w.
import { useEffect, useRef } from 'react'
import { COLORS, labelOf, logoUrl, SECTORS, tiles } from '../story/film'
import { FIGURES } from '../components/P02-C03-CompanyStatistics/content'
import { ss, story } from '../story/clock'
import { onPicture } from '../story/picture'
import styles from './clients.module.css'

const W = 488 // a tile face in CSS pixels
const H = 308

export default function Tiles() {
  const root = useRef(null)
  const faces = useRef([])
  const names = useRef({})

  useEffect(() => {
    let off = null
    let left = false
    const draw = (shots, signs, { index, x, y, width, height }) => {
      const open = new Set()
      for (const [i, logo, name, ...at] of shots[index]) {
        const [ax, ay, bx, by, bw, dx, dy, dw] = at.map((v) => v / 1e4)
        const o = [x + ax * width, y + ay * height]
        // One CSS pixel along an edge of the tile.
        const along = (u, v, w, n) => [(u * width + w * x - o[0]) / n, (v * height + w * y - o[1]) / n, (w - 1) / n]
        const r = along(bx, by, bw, W)
        const d = along(dx, dy, dw, H)
        const el = faces.current[i]
        el.style.transform = `matrix3d(${r[0]},${r[1]},0,${r[2]},${d[0]},${d[1]},0,${d[2]},0,0,1,0,${o[0]},${o[1]},0,1)`
        el.style.visibility = 'visible'
        el.firstElementChild.style.opacity = logo / 100
        el.lastElementChild.style.opacity = name / 100
        open.add(i)
      }
      faces.current.forEach((el, i) => { if (!open.has(i)) el.style.visibility = 'hidden' })
      // Names of the four sectors, once the whole network is in the picture, and
      // the captions below the three company figures.
      const { All, Figures } = story.stops
      const T = index / story.fps
      for (const [name, el] of Object.entries(names.current)) {
        const at = signs[index]?.[name]
        const sector = SECTORS.includes(name)
        el.style.opacity = !at ? 0 : sector ? ss(All - 0.7, All - 0.1, T) : ss(Figures - 0.5, Figures - 0.1, T) * (1 - ss(Figures + 0.15, Figures + 0.5, T))
        if (at) el.style.transform = `translate(${x + at[0] * width}px, ${y + at[1] * height}px) translate(${sector ? '0, -100%' : '-50%, 0'})`
      }
    }
    import('../story/shots.json').then(({ default: { shots, signs } }) => {
      if (!left) off = onPicture((picture) => { if (!picture.width) return
        draw(shots, signs, picture)
        // The logos arrive together with their picture.
        if (picture.slide) root.current.animate([{ transform: `translateY(${picture.slide}px)`, opacity: 0 }, { transform: 'none', opacity: 1 }], picture.move)
      })
    }, (error) => console.error('LCG06 logo places:', error.message))
    return () => {
      left = true
      off?.()
    }
  }, [])

  return (
    <div ref={root} className={styles.tiles}>
      {tiles.map(({ id, file, logo, lines, size }, i) => (
        <div key={id} ref={(el) => { faces.current[i] = el }} className={styles.face} style={{ width: W, height: H }}>
          <img src={logoUrl(file)} width={logo[0]} height={logo[1]} alt="" decoding="async" />
          <p style={{ fontSize: size }}>{lines.map((line) => <span key={line}>{line}</span>)}</p>
        </div>
      ))}
      {SECTORS.map((name) => <p key={name} ref={(el) => { names.current[name] = el }} className={styles.sign} style={{ color: COLORS[name] }}>{labelOf(name)}</p>)}
      {FIGURES.map(({ stop, caption }) => <p key={stop} ref={(el) => { names.current[stop] = el }} className={`${styles.sign} ${styles.caption}`}>{caption}</p>)}
    </div>
  )
}
