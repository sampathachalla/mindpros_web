// PHASE00 - "Back to desk", fixed at the top left once the visitor has left the
// opening desk picture. Same place and look as the button in the close-ups.
// In the scenes inside the PC, "PC overview" stands beside it.
import { useEffect, useState } from 'react'
import { createPortal } from 'react-dom'
import { getGSAP } from '../../core/animation/GSAPController'
import { scrollToY } from '../../core/scrolling/LenisProvider'
import { jumpTo } from './jump'

const AWAY = 0.25 // screens scrolled before the button shows

export default function BackToDesk() {
  const [away, setAway] = useState(false)
  const [inside, setInside] = useState(false)

  useEffect(() => {
    const update = () => {
      setAway(window.scrollY > window.innerHeight * AWAY)
      const [from, to] = ['PC-OVERVIEW', 'PC-EXIT'].map((id) => getGSAP().ScrollTrigger.getById(`scene:${id}`))
      setInside(Boolean(from && to) && window.scrollY >= from.end && window.scrollY < to.start)
    }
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
    <div className="mp-page-buttons">
      <button type="button" className="mp-zoom-back is-open" onClick={() => scrollToY(0, { immediate: true })}>
        ← Back to desk
      </button>
      {inside && (
        <button type="button" className="mp-zoom-back is-open" onClick={() => jumpTo('PC-OVERVIEW')}>
          PC overview
        </button>
      )}
    </div>,
    document.body,
  )
}
