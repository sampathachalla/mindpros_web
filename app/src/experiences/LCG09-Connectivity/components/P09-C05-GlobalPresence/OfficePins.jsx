// P09-C05 · the five office pins on the map: a pin rises while it or its office in
// the list is pointed at. Only while the film stands on the picture with all five.
import { useEffect, useState } from 'react'
import { onStory } from '../../story/clock'
import { MAP, SIZE, stillOf } from '../../story/film'
import { offices } from '../../story/offices'
import OnPicture from '../../ui/OnPicture'
import styles from './styles.module.css'

// In the picture with all five offices, in its pixels: the head of the pin, where its stem comes out of the
// foot, the width of the stem, and how far beside it the map looks alike.
const PINS = [
  { head: [783.5, 326.8], r: 13.5, foot: [780, 386], stem: 22, beside: 36 },
  { head: [480.2, 527.4], r: 11.5, foot: [484.5, 552], stem: 12, beside: -32 },
  { head: [690.5, 462], r: 10.5, foot: [690.5, 486], stem: 12, beside: -32 },
  { head: [732, 276], r: 8.3, foot: [732, 304], stem: 11, beside: 28 },
  { head: [884.8, 225.7], r: 8.5, foot: [882, 254], stem: 11, beside: -28 },
]
const RISE = 30

export default function OfficePins({ lit, onLight, onChoose }) {
  const [near, setNear] = useState(false) // the picture is loaded a little before it is needed
  useEffect(() => onStory((T) => setNear(Math.abs(T - MAP) < 4)), [])
  return (
    <OnPicture only={MAP} aria-hidden="true">
      <svg viewBox={`0 0 ${SIZE.width} ${SIZE.height}`} className={styles.map}>
        <defs>
          <linearGradient id="mp-pin-stem">
            <stop offset="0" stopColor="#1c2836" />
            <stop offset="0.28" stopColor="#8fa3b8" />
            <stop offset="0.45" stopColor="#dbe7f2" />
            <stop offset="0.68" stopColor="#536478" />
            <stop offset="1" stopColor="#141d28" />
          </linearGradient>
          <radialGradient id="mp-pin-soft">
            <stop offset="0.7" stopColor="#fff" />
            <stop offset="1" stopColor="#000" />
          </radialGradient>
        </defs>
        {PINS.map(({ head: [x, y], r, foot: [fx, fy], stem, beside }, i) => {
          const long = Math.hypot(x - fx, y - fy)
          const turn = (Math.atan2(x - fx, fy - y) * 180) / Math.PI
          return (
            <g key={offices[i].name}>
              {near && (
                <g className={styles.pin} data-lit={lit === i}>
                  {/* The map beside the pin covers the head where it was. */}
                  <mask id={`mp-pin-${i}`} maskUnits="userSpaceOnUse" x={x - 2 * r} y={y - 2 * r} width={4 * r} height={4 * r}>
                    <circle cx={x} cy={y} r={r * 1.6} fill="url(#mp-pin-soft)" />
                  </mask>
                  <g mask={`url(#mp-pin-${i})`}>
                    <image href={stillOf(MAP)} x={-beside} width={SIZE.width} height={SIZE.height} />
                  </g>
                  <g transform={`translate(${fx} ${fy}) rotate(${turn})`}>
                    <rect className={styles.stem} style={{ '--down': long / (long + RISE) }} x={-stem / 2} y={-long - RISE} width={stem} height={long + RISE} rx="2" fill="url(#mp-pin-stem)" />
                    <circle className={styles.head} style={{ '--rise': `${-RISE}px` }} cy={-long} r={r} />
                  </g>
                </g>
              )}
              <rect className={styles.hit} x={Math.min(x, fx) - 24} y={y - r - 8} width={Math.abs(x - fx) + 48} height={fy - y + r + 28} onPointerEnter={() => onLight(i)} onPointerLeave={() => onLight(-1)} onClick={() => onChoose(i)} />
            </g>
          )
        })}
      </svg>
    </OnPicture>
  )
}
