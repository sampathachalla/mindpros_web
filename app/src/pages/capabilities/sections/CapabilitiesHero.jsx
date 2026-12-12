import { useContext, useEffect, useState } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'
import { CAPABILITIES_HERO } from '../capabilitiesContent'
import HeroAtmosphere from './HeroAtmosphere'

const HEADLINE_WORDS = [
  { text: 'One', emphasis: true },
  { text: 'partner', emphasis: true },
  { text: 'from', emphasis: false },
  { text: 'talent', emphasis: true },
  { text: 'to', emphasis: false },
  { text: 'operations.', emphasis: true },
]

export default function CapabilitiesHero({ mode, reducedMotion }) {
  const pageLevel = useContext(HeadingLevelContext)
  const Title = pageLevel === 2 ? 'h2' : 'h1'
  const [entered, setEntered] = useState(mode === 'reduced' || reducedMotion)

  useEffect(() => {
    if (mode === 'reduced' || reducedMotion) {
      setEntered(true)
      return undefined
    }

    const frame = window.requestAnimationFrame(() => setEntered(true))
    return () => window.cancelAnimationFrame(frame)
  }, [mode, reducedMotion])

  const goToDeliver = () => {
    const target = document.getElementById('section-2.2')
    if (!target) return
    target.scrollIntoView({
      behavior: reducedMotion ? 'auto' : 'smooth',
      block: 'start',
    })
  }

  return (
    <section
      id="section-2.1"
      aria-labelledby="section-2.1-title"
      className="cap-hero"
      data-motion={reducedMotion ? 'reduced' : 'ready'}
      data-entered={entered ? 'true' : 'false'}
    >
      <HeroAtmosphere reducedMotion={reducedMotion} />
      <div className="cap-hero-copy">
        <p className="cap-kicker">{CAPABILITIES_HERO.label}</p>
        <Title id="section-2.1-title" className="cap-hero-title">
          <span className="cap-sr-only">{CAPABILITIES_HERO.headline}</span>
          <span aria-hidden="true">
            {HEADLINE_WORDS.map((word) => (
              <span
                key={word.text}
                className={`cap-word${word.emphasis ? ' is-emphasis' : ''}`}
              >
                {word.text}
              </span>
            ))}
          </span>
        </Title>
        <p className="cap-hero-body">{CAPABILITIES_HERO.description}</p>
        <button
          type="button"
          className="cap-hero-cta cap-focus"
          onClick={goToDeliver}
        >
          {CAPABILITIES_HERO.cta}
          <span className="cap-cta-arrow" aria-hidden="true">
            ↓
          </span>
        </button>
      </div>
    </section>
  )
}
