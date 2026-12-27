// PHASE00 · The overview's text over the last part of the zoom into the PC. It is only
// a picture of it: the overview itself (PcOverview.jsx) takes over when the camera rests.
import { useLayoutEffect, useRef } from 'react'
import { getGSAP } from '../../core/animation/GSAPController'
import { startText } from './arrival'
import PcOverviewText from './PcOverviewText'
import { PARTS } from './pcScenes.config'
import styles from './pcScenes.module.css'

const SHADE_SECONDS = 1.2

export default function PcArrival() {
  const ref = useRef(null)
  useLayoutEffect(() => {
    const shade = getGSAP().gsap.fromTo(ref.current, { '--shade': 0 }, { '--shade': 1, duration: SHADE_SECONDS, ease: 'power1.inOut' })
    const reveal = startText(ref.current)
    return () => {
      shade.kill()
      reveal.revert()
    }
  }, [])
  return (
    <div ref={ref} className={styles.overlay} aria-hidden="true" inert>
      <div className={styles.shade} />
      <PcOverviewText />
      {/* The dots wait for the still picture; they only keep the timing the same. */}
      {PARTS.map(({ id }) => <span key={id} data-marker hidden />)}
    </div>
  )
}
