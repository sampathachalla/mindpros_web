// BUILD · Stands in for the page's scrollbar: a ring at the bottom right that fills up over
// the whole page. A click plays the next step (swipe.js), and from the end back to the start.
// It looks like the ring of the desk version (phase00/ScrollRing.jsx).
import { useLayoutEffect, useState } from 'react'
import { prefersReducedMotion } from '../../core/animation/GSAPController'
import { scrollToY } from '../../core/scrolling/LenisProvider'
import { jumpTo } from '../phase00/jump'
import styles from './ring.module.css'
import { SCENES } from './story'
import { step } from './swipe'

const goOn = () => (prefersReducedMotion() ? scrollToY(window.scrollY + window.innerHeight) : step(1))

export default function BuildRing() {
  const [percent, setPercent] = useState(0)
  const done = percent === 100

  useLayoutEffect(() => {
    const update = () => {
      const length = document.documentElement.scrollHeight - window.innerHeight
      setPercent(length > 0 ? Math.min(100, Math.max(0, Math.round((window.scrollY / length) * 100))) : 0)
    }
    update()
    window.addEventListener('scroll', update, { passive: true })
    window.addEventListener('resize', update)
    return () => {
      window.removeEventListener('scroll', update)
      window.removeEventListener('resize', update)
    }
  }, [])

  return (
    <button
      type="button"
      className={styles.ring}
      aria-label={`${percent}% scrolled. ${done ? 'Back to the start' : 'Scroll on'}`}
      onClick={() => (done ? jumpTo(SCENES[0].id, 0) : goOn())}
    >
      <svg viewBox="0 0 48 48" aria-hidden="true">
        <circle cx="24" cy="24" r="22" />
        <circle cx="24" cy="24" r="22" pathLength="100" strokeDasharray={`${percent} 100`} opacity={percent ? 1 : 0} />
      </svg>
      <span aria-hidden="true">{percent}%</span>
    </button>
  )
}
