import { useEffect, useState } from 'react'
import CapabilitiesHero from './sections/CapabilitiesHero'
import HowWeEngage from './sections/HowWeEngage'
import WhatWeDeliver from './sections/WhatWeDeliver'
import useCapabilitiesMode from './useCapabilitiesMode'
import './capabilities.css'

export default function CapabilitiesPage() {
  const mode = useCapabilitiesMode()
  const reducedMotion = mode === 'reduced'
  const [bentoRevealed, setBentoRevealed] = useState(reducedMotion)

  useEffect(() => {
    if (reducedMotion) {
      setBentoRevealed(true)
      return undefined
    }

    const node = document.getElementById('section-2.2')
    if (!node || typeof IntersectionObserver === 'undefined') {
      setBentoRevealed(true)
      return undefined
    }

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setBentoRevealed(true)
          observer.disconnect()
        }
      },
      { threshold: 0.16, rootMargin: '0px 0px -8% 0px' },
    )

    observer.observe(node)
    return () => observer.disconnect()
  }, [reducedMotion])

  return (
    <div
      className="cap-page"
      data-mode={mode}
      data-motion={reducedMotion ? 'reduced' : 'ready'}
      data-bento-revealed={bentoRevealed ? 'true' : 'false'}
    >
      <CapabilitiesHero mode={mode} reducedMotion={reducedMotion} />
      <HowWeEngage mode={mode} />
      <WhatWeDeliver reducedMotion={reducedMotion} />
    </div>
  )
}
