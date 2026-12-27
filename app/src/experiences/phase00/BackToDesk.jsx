// PHASE00 - "Back to desk", fixed at the top left once the visitor has left the
// opening desk picture. Same place and look as the button in the close-ups.
// The camera pulls out of the device of the section on screen (DeskZoom.jsx).
import { useEffect, useState } from 'react'
import { createPortal } from 'react-dom'
import { scrollToY } from '../../core/scrolling/LenisProvider'
import { read } from './ScrollRing'
import Arrow from '../../components/Arrow'

const AWAY = 0.25 // screens scrolled before the button shows

// leaveRef.current pulls the camera out of one device; false when it cannot.
export default function BackToDesk({ leaveRef }) {
  const [away, setAway] = useState(false)

  useEffect(() => {
    const update = () => setAway(window.scrollY > window.innerHeight * AWAY)
    update()
    window.addEventListener('scroll', update, { passive: true })
    window.addEventListener('resize', update)
    return () => {
      window.removeEventListener('scroll', update)
      window.removeEventListener('resize', update)
    }
  }, [])

  const back = () => {
    const device = read()?.item ?? 'keyboard' // nothing at the footer: the last section
    if (!leaveRef.current?.(device)) scrollToY(0, { immediate: true })
  }

  if (!away) return null
  return createPortal(
    <div className="mp-page-buttons">
      <button type="button" className="mp-btn mp-btn-plain mp-zoom-back is-open" aria-label="Back to the desk" onClick={back}>
        <Arrow to="left" /> Back
      </button>
    </div>,
    document.body,
  )
}
