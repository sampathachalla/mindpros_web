// PHASE00 · Stands in for the scrollbar (hidden in scrollRing.module.css): a ring at
// the top right that fills up as the visitor scrolls through one desk item's
// section, then starts again at the next. A click moves one screen on.
import { useEffect, useState } from 'react'
import { createPortal } from 'react-dom'
import { getGSAP } from '../../core/animation/GSAPController'
import { scrollToY } from '../../core/scrolling/LenisProvider'
import { titleOf } from './deskLinks'
import styles from './scrollRing.module.css'

// Where each item's section starts, in page order: its first scene, or the element
// itself while that scene has no trigger (reduced motion, still loading).
const STARTS = [
  ['codex', 'P03-C01', 'section-2'],
  ['spark', 'P07-C01', 'section-8'],
  ['monitor-main', 'P04-C01', 'P04-C01'],
  ['router', 'LCG06-ENTER', 'section-5'],
  ['monitor-left', 'TR_LCG06_to_LCG07', 'section-3'],
  ['webcam', 'LCG08-ENTER', 'section-7'],
  ['keyboard', 'TR_LCG08_to_LCG09', 'section-9'],
]
const AWAY = 0.25 // screens scrolled before the ring shows, as in BackToDesk.jsx

const topOf = (element) => element.getBoundingClientRect().top + window.scrollY

export function read() {
  const y = window.scrollY
  const main = document.getElementById('main-content')
  const end = main ? topOf(main) + main.offsetHeight - window.innerHeight : Infinity
  // At the footer the story is over, and its own button stands in this corner.
  if (y <= window.innerHeight * AWAY || y > end + 8) return null
  let item = 'pc'
  let from = 0
  let to = end
  for (const [id, scene, anchor] of STARTS) {
    const element = document.getElementById(anchor)
    const start = getGSAP().ScrollTrigger.getById(`scene:${scene}`)?.start ?? (element && topOf(element))
    if (start == null) continue
    if (start > y + 1) {
      to = start
      break
    }
    item = id
    from = start
  }
  const percent = Math.round(((y - from) / Math.max(1, to - from)) * 100)
  return { item, percent: Math.min(100, Math.max(0, percent)) }
}

export default function ScrollRing() {
  const [at, setAt] = useState(null)

  useEffect(() => {
    const update = () => {
      const next = read()
      setAt((now) => (now?.item === next?.item && now?.percent === next?.percent ? now : next))
    }
    update()
    window.addEventListener('scroll', update, { passive: true })
    window.addEventListener('resize', update)
    return () => {
      window.removeEventListener('scroll', update)
      window.removeEventListener('resize', update)
    }
  }, [])

  if (!at) return null
  const title = titleOf(at.item)
  return createPortal(
    <button
      type="button"
      className={styles.ring}
      aria-label={`${title}, ${at.percent}% scrolled. Scroll on`}
      onClick={() => scrollToY(window.scrollY + window.innerHeight)}
    >
      <svg viewBox="0 0 48 48" aria-hidden="true">
        <circle cx="24" cy="24" r="22" />
        <circle cx="24" cy="24" r="22" pathLength="100" strokeDasharray={`${at.percent} 100`} opacity={at.percent ? 1 : 0} />
      </svg>
      <span aria-hidden="true">{at.percent}%</span>
      <span className={styles.name} aria-hidden="true">{title}</span>
    </button>,
    document.body,
  )
}
