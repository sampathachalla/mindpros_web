// PHASE00 · The main (landscape) monitor's dashboard. The screen stays dark
// until the visitor clicks the main monitor; as the camera arrives it powers
// on and builds itself: the panels light up, then the figures, the chart, the
// messages, the code, the task cards, the list and the ring arrive in turn.
// Every piece is cut from the same 1024 × 576 picture (main.webp) and laid
// over an empty copy of it (main-base.webp), so the finished screen is exactly
// the original picture.
import styles from './mainDashboard.module.css'

const dir = `${import.meta.env.BASE_URL}cinematic/phase00/screens/`
const FULL = `${dir}main.webp`
const BASE = `${dir}main-base.webp`

// [x0, y0, x1, y1] in the picture's pixels, then the start delay in seconds.
const PANELS = [
  [0, 0, 1024, 44, 0.05],
  [16, 52, 336, 300, 0.15],
  [352, 52, 672, 300, 0.25],
  [688, 52, 1008, 300, 0.35],
  [16, 316, 504, 560, 0.45],
  [520, 316, 1008, 560, 0.55],
]

const PIECES = [
  ...[[28, 88, 120, 132], [130, 88, 222, 132], [232, 88, 324, 132]].map((r, i) => ({ r, kind: 'pop', at: 0.75 + i * 0.1 })),
  { r: [28, 140, 324, 290], kind: 'rise', at: 0.95 },
  { r: [362, 258, 662, 290], kind: 'fade', at: 0.8 },
  ...[[364, 88, 548, 126], [506, 132, 660, 170], [364, 176, 598, 228], [536, 234, 660, 260]].map((r, i) => ({ r, kind: i % 2 ? 'right' : 'left', at: 1.0 + i * 0.4 })),
  { r: [726, 86, 998, 294], kind: 'type', at: 0.9 },
  ...[[26, 352, 138, 550], [144, 352, 256, 550], [262, 352, 374, 550], [380, 352, 492, 550]].map((r, i) => ({ r, kind: 'drop', at: 1.05 + i * 0.15 })),
  ...[[530, 354, 860, 388], [530, 392, 870, 426], [530, 430, 902, 464], [530, 468, 860, 502], [530, 506, 886, 540]].map((r, i) => ({ r, kind: 'slide', at: 1.2 + i * 0.12 })),
  { r: [876, 392, 990, 504], kind: 'spin', at: 1.5 },
]

function tile([x0, y0, x1, y1], src, at, kind) {
  return {
    className: `${styles.tile} ${styles[kind]}`,
    style: {
      left: x0,
      top: y0,
      width: x1 - x0,
      height: y1 - y0,
      backgroundImage: `url(${src})`,
      backgroundPosition: `${-x0}px ${-y0}px`,
      animationDelay: `${at}s`,
    },
  }
}

export default function MainDashboard({ on }) {
  if (!on) return null
  return (
    <div className={styles.screen}>
      {PANELS.map(([x0, y0, x1, y1, at]) => (
        <div key={`${x0}-${y0}`} {...tile([x0, y0, x1, y1], BASE, at, 'panel')} />
      ))}
      {PIECES.map(({ r, kind, at }) => (
        <div key={r.join('-')} {...tile(r, FULL, at, kind)} />
      ))}
    </div>
  )
}
