import { useRef } from 'react'
import { ArrowIcon, KineticText, useHeadingTags } from '../../products/sections/shared'
import { usePageVisible, useReveal } from '../../products/useProductsMotion'
import { CONTACT_HERO, CONTACT_ROUTES_INTRO } from '../contactContent'

export default function ContactHero() {
  const { PageTag } = useHeadingTags()
  const rootRef = useRef(null)
  const { revealed, inView, reducedMotion } = useReveal(rootRef, { threshold: 0.1, once: false })
  const pageVisible = usePageVisible()
  const live = !reducedMotion && inView && pageVisible

  return (
    <section
      ref={rootRef}
      className="ch-root"
      aria-labelledby="contact-hero-title"
      data-revealed={revealed ? 'true' : 'false'}
      data-motion={reducedMotion ? 'reduced' : 'ready'}
      data-live={live ? 'true' : 'false'}
    >
      <div className="ch-atmosphere" aria-hidden="true">
        <span className="ch-sweep" />
        {[0, 1, 2, 3].map((ring) => (
          <span key={ring} className="ch-ring" style={{ '--ring': ring }} />
        ))}
        <span className="ch-core" />
      </div>

      <div className="ch-copy">
        <p className="pk-eyebrow">{CONTACT_HERO.label}</p>
        <PageTag id="contact-hero-title" className="ch-title">
          <KineticText parts={CONTACT_HERO.lines} breakAfter />
        </PageTag>
        <p className="ch-description">{CONTACT_HERO.description}</p>
        <a className="ch-cta" href={`#${CONTACT_ROUTES_INTRO.id}`}>
          {CONTACT_HERO.cta}
          <ArrowIcon direction="down" />
        </a>
      </div>
    </section>
  )
}
