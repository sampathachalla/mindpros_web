import { useRef } from 'react'
import { SHAPE_SOLUTIONS } from '../productsContent'
import { useReveal, useTilt } from '../useProductsMotion'
import { SectionIntro, useHeadingTags } from './shared'

function ThemeGlyph({ id }) {
  if (id === 'ai') {
    return (
      <svg className="ps-glyph ps-glyph-ai" viewBox="0 0 64 64" aria-hidden="true" focusable="false">
        <rect className="ps-draw" x="16" y="20" width="32" height="26" rx="7" />
        <path className="ps-draw" d="M32 12 V20 M24 46 V52 M40 46 V52" />
        <circle className="ps-pulse" cx="32" cy="11" r="3" />
        <circle className="ps-eye" cx="25.5" cy="32" r="3" />
        <circle className="ps-eye ps-eye-b" cx="38.5" cy="32" r="3" />
        <path className="ps-draw" d="M26 39 H38" />
      </svg>
    )
  }

  if (id === 'government') {
    return (
      <svg className="ps-glyph ps-glyph-government" viewBox="0 0 64 64" aria-hidden="true" focusable="false">
        <path className="ps-draw" d="M10 24 L32 12 L54 24 Z" />
        <path className="ps-draw ps-col" d="M16 28 V46" />
        <path className="ps-draw ps-col" d="M26 28 V46" />
        <path className="ps-draw ps-col" d="M38 28 V46" />
        <path className="ps-draw ps-col" d="M48 28 V46" />
        <path className="ps-draw" d="M10 50 H54" />
      </svg>
    )
  }

  return (
    <svg className="ps-glyph ps-glyph-enterprise" viewBox="0 0 64 64" aria-hidden="true" focusable="false">
      <rect className="ps-draw" x="12" y="22" width="40" height="28" rx="5" />
      <path className="ps-draw" d="M25 22 V17 C25 15 27 14 29 14 H35 C37 14 39 15 39 17 V22" />
      <path className="ps-draw" d="M12 33 H52" />
      <rect className="ps-lock" x="28" y="30" width="8" height="7" rx="1.5" />
    </svg>
  )
}

export default function ShapeSolutions() {
  const { SectionTag, ItemTag } = useHeadingTags()
  const rootRef = useRef(null)
  const { revealed, reducedMotion } = useReveal(rootRef, { threshold: 0.18 })
  const tilt = useTilt(reducedMotion)

  return (
    <section
      ref={rootRef}
      className="ps-root"
      data-revealed={revealed ? 'true' : 'false'}
      data-motion={reducedMotion ? 'reduced' : 'ready'}
    >
      <SectionIntro
        label={SHAPE_SOLUTIONS.label}
        headline={SHAPE_SOLUTIONS.headline}
        description={SHAPE_SOLUTIONS.description}
        SectionTag={SectionTag}
        revealed={revealed}
      />

      <ul className="ps-grid">
        {SHAPE_SOLUTIONS.themes.map((theme, index) => (
          <li key={theme.id} className="ps-item" style={{ '--stagger': index }}>
            <article
              className="ps-card"
              onPointerMove={tilt.onPointerMove}
              onPointerLeave={tilt.onPointerLeave}
            >
              <span className="po-light" aria-hidden="true" />
              <ThemeGlyph id={theme.id} />
              <ItemTag className="ps-title">{theme.title}</ItemTag>
              <p className="ps-copy">{theme.description}</p>
            </article>
          </li>
        ))}
      </ul>
    </section>
  )
}
