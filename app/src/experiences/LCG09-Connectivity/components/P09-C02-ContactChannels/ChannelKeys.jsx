// P09-C02 · the four keys beside the list of channels: a key rises while it or its
// text is pointed at, and is the same link. Only while the film stands on the picture of the list.
import { useEffect, useState } from 'react'
import { onStory } from '../../story/clock'
import { SIZE, stillOf } from '../../story/film'
import { LIST } from '../../story/ways'
import OnPicture from '../../ui/OnPicture'
import { channels } from './content'
import styles from './styles.module.css'

// In the picture of the list, in its pixels. box: the key and the object on it, shape: their outline.
const KEYS = [
  { box: [482, 355, 176, 220], shape: 'M496 352 L626 352 L622 424 L629 440 L639 468 L657 546 L650 573 L608 575 L597 550 L482 550 L498 440 Z' },
  { box: [662, 355, 182, 207], shape: 'M679 352 L822 352 L821 436 L817 442 L826 473 L846 544 L842 560 L801 562 L789 537 L664 541 L680 446 Z' },
  { box: [846, 328, 182, 221], shape: 'M868 396 L862 385 L862 340 L905 312 L960 312 L1004 340 L998 388 L990 421 L998 434 L1003 450 L1031 536 L1028 548 L999 550 L987 524 L866 526 L852 543 L843 538 L867 443 Z' },
  { box: [1030, 316, 184, 221], shape: 'M1047 342 L1080 314 L1164 314 L1180 345 L1176 425 L1184 437 L1214 531 L1194 538 L1181 512 L1050 515 L1036 535 L1025 520 L1046 408 Z' },
]
const view = `0 0 ${SIZE.width} ${SIZE.height}`

// Below the text, so that a text in front of a key stays the one that is pointed at.
export function KeyLinks({ onLight }) {
  return (
    <OnPicture only={LIST} aria-hidden="true">
      <svg viewBox={view} className={styles.keys}>
        {KEYS.map(({ box: [x, y, width, height] }, i) => (
          <a key={channels[i].kind} href={channels[i].href} tabIndex={-1} onPointerEnter={() => onLight(i)} onPointerLeave={() => onLight(-1)}>
            <rect className={styles.hit} x={x} y={y} width={width} height={height} />
          </a>
        ))}
      </svg>
    </OnPicture>
  )
}

// The key is a piece of the film's own picture that moves up; its lower edge melts into the key below it.
export function RisingKeys({ lit }) {
  const [near, setNear] = useState(false) // the picture is loaded a little before it is needed
  useEffect(() => onStory((T) => setNear(Math.abs(T - LIST) < 4)), [])
  return (
    <OnPicture only={LIST} aria-hidden="true">
      <svg viewBox={view} className={styles.keys}>
        {near && KEYS.map(({ box: [x, y, width, height], shape }, i) => (
          <g key={channels[i].kind} className={styles.rising} data-lit={lit === i} style={{ transformOrigin: `${x + width / 2}px ${y + height}px` }}>
            <linearGradient id={`mp-key-fade-${i}`} gradientUnits="userSpaceOnUse" x1="0" x2="0" y1={y + height - 50} y2={y + height - 22}>
              <stop offset="0" stopColor="#fff" />
              <stop offset="1" stopColor="#000" />
            </linearGradient>
            <mask id={`mp-key-${i}`} maskUnits="userSpaceOnUse" x={x - 10} y={y - 20} width={width + 20} height={height + 30}>
              <path d={shape} fill={`url(#mp-key-fade-${i})`} />
            </mask>
            <image href={stillOf(LIST)} width={SIZE.width} height={SIZE.height} mask={`url(#mp-key-${i})`} />
          </g>
        ))}
      </svg>
    </OnPicture>
  )
}
