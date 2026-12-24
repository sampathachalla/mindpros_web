// PHASE00 - "Back to desk", fixed at the top left once the visitor has left the
// opening desk picture. Same place and look as the button in the close-ups.
import { useEffect, useState } from 'react'
import { createPortal } from 'react-dom'
import { scrollToY } from '../../core/scrolling/LenisProvider'

const AWAY = 0.25 // screens scrolled before the button shows

export default function BackToDesk() {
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

  if (!away) return null
  return createPortal(
    <button type="button" className="mp-zoom-back is-open is-fixed" onClick={() => scrollToY(0, { immediate: true })}>
      ← Back to desk
    </button>,
    document.body,
  )
}
