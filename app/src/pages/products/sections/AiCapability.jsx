import { useRef } from 'react'
import { Link } from 'react-router-dom'
import { AI_CAPABILITY, CONTACT_TARGET } from '../productsContent'
import { usePageVisible, useReveal } from '../useProductsMotion'
import { ArrowIcon, KineticText, useHeadingTags } from './shared'

function TileGlyph({ id }) {
  const paths = {
    information: <path d="M4 5 H10 C11 5 12 6 12 7 V19 C12 18 11 17 10 17 H4 Z M20 5 H14 C13 5 12 6 12 7 V19 C12 18 13 17 14 17 H20 Z" />,
    workflows: <path d="M4 5 H10 V9 H4 Z M14 5 H20 V9 H14 Z M9 15 H15 V19 H9 Z M7 9 V12 H17 V9 M12 12 V15" />,
    outcomes: <path d="M5 19 V13 M10 19 V8 M15 19 V11 M20 19 V5" />,
    oversight: <path d="M9 11 A3.5 3.5 0 1 0 9 4 A3.5 3.5 0 1 0 9 11 Z M3 20 C3 15.5 15 15.5 15 20 M16 13 L18 15 L22 10" />,
  }

  return (
    <svg className="pa-glyph" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
      <g fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round">
        {paths[id]}
      </g>
    </svg>
  )
}

export default function AiCapability() {
  const { SectionTag } = useHeadingTags()
  const rootRef = useRef(null)
  const { revealed, inView, reducedMotion } = useReveal(rootRef, { threshold: 0.25, once: false })
  const pageVisible = usePageVisible()
  const live = !reducedMotion && inView && pageVisible

  return (
    <section
      ref={rootRef}
      className="pa-root"
      data-revealed={revealed ? 'true' : 'false'}
      data-live={live ? 'true' : 'false'}
      data-motion={reducedMotion ? 'reduced' : 'ready'}
    >
      <div className="pa-copy">
        <p className="pk-eyebrow">{AI_CAPABILITY.label}</p>
        <SectionTag className="pa-title">
          <KineticText parts={AI_CAPABILITY.headline} />
        </SectionTag>
        <p className="pa-description">{AI_CAPABILITY.description}</p>
        <Link className="pa-cta" to={CONTACT_TARGET}>
          {AI_CAPABILITY.cta}
          <ArrowIcon />
        </Link>
      </div>

      <ul className="pa-tiles">
        {AI_CAPABILITY.tiles.map((tile, index) => (
          <li key={tile.id} className="pa-tile" style={{ '--stagger': index }}>
            <span className="pa-tile-icon">
              <TileGlyph id={tile.id} />
            </span>
            <span className="pa-tile-label">{tile.label}</span>
          </li>
        ))}
      </ul>
    </section>
  )
}
