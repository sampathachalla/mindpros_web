import { useRef } from 'react'
import { SectionIntro, useHeadingTags } from '../../products/sections/shared'
import { useReveal, useTilt } from '../../products/useProductsMotion'
import { CONTACT_ROUTES, CONTACT_ROUTES_INTRO } from '../contactContent'
import ContactIcon from './ContactIcon'

export default function ContactRoutes() {
  const { SectionTag, ItemTag } = useHeadingTags()
  const rootRef = useRef(null)
  const { revealed, reducedMotion } = useReveal(rootRef, { threshold: 0.15 })
  const tilt = useTilt(reducedMotion)

  return (
    <section
      ref={rootRef}
      id={CONTACT_ROUTES_INTRO.id}
      className="cr-root"
      data-revealed={revealed ? 'true' : 'false'}
      data-motion={reducedMotion ? 'reduced' : 'ready'}
    >
      <SectionIntro
        label={CONTACT_ROUTES_INTRO.label}
        headline={CONTACT_ROUTES_INTRO.headline}
        description={CONTACT_ROUTES_INTRO.description}
        SectionTag={SectionTag}
        revealed={revealed}
      />

      <ul className="cr-grid">
        {CONTACT_ROUTES.map((route, index) => (
          <li key={route.id} className="cr-item" style={{ '--stagger': index }}>
            <a
              className="cr-card"
              href={route.href}
              onPointerMove={tilt.onPointerMove}
              onPointerLeave={tilt.onPointerLeave}
            >
              <span className="po-light" aria-hidden="true" />
              <span className="cr-icon">
                <ContactIcon name={route.id} />
              </span>
              <span className="cr-body">
                <span className="cr-label">{route.label}</span>
                <ItemTag className="cr-value">{route.value}</ItemTag>
                <span className="cr-description">{route.description}</span>
              </span>
              <ContactIcon name="external" className="cr-external" />
            </a>
          </li>
        ))}
      </ul>
    </section>
  )
}
