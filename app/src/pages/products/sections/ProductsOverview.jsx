import { useRef } from 'react'
import { Link } from 'react-router-dom'
import { CONTACT_TARGET, PRODUCTS, PRODUCTS_OVERVIEW, productAnchor } from '../productsContent'
import { useReveal, useTilt } from '../useProductsMotion'
import ProductIcon from './ProductIcon'
import { ArrowIcon, SectionIntro, useHeadingTags } from './shared'

export default function ProductsOverview() {
  const { SectionTag, ItemTag } = useHeadingTags()
  const rootRef = useRef(null)
  const { revealed, reducedMotion } = useReveal(rootRef, { threshold: 0.12 })
  const tilt = useTilt(reducedMotion)

  return (
    <section
      ref={rootRef}
      id={PRODUCTS_OVERVIEW.id}
      className="po-root"
      data-revealed={revealed ? 'true' : 'false'}
      data-motion={reducedMotion ? 'reduced' : 'ready'}
    >
      <SectionIntro
        label={PRODUCTS_OVERVIEW.label}
        headline={PRODUCTS_OVERVIEW.headline}
        description={PRODUCTS_OVERVIEW.description}
        SectionTag={SectionTag}
        revealed={revealed}
      />

      <ul className="po-grid">
        {PRODUCTS.map((product, index) => (
          <li key={product.id} className="po-item" style={{ '--stagger': index }}>
            <article
              className="po-card"
              aria-labelledby={`${product.id}-card-title`}
              onPointerMove={tilt.onPointerMove}
              onPointerLeave={tilt.onPointerLeave}
            >
              <span className="po-light" aria-hidden="true" />
              <div className="po-card-top">
                <p className="po-code">{product.code}</p>
                <span className="po-icon">
                  <ProductIcon logo={product.logo} />
                </span>
              </div>
              <ItemTag id={`${product.id}-card-title`} className="po-name">
                {product.name}
              </ItemTag>
              <p className="po-tagline">{product.tagline}</p>
              <p className="po-summary">{product.summary}</p>
              <div className="po-actions">
                <a className="po-explore" href={`#${productAnchor(product.id)}`}>
                  {PRODUCTS_OVERVIEW.exploreLabel}
                  <span className="sr-only">{` for ${product.name}`}</span>
                  <ArrowIcon direction="down" />
                </a>
                <Link className="pk-button" to={CONTACT_TARGET}>
                  {PRODUCTS_OVERVIEW.walkthroughLabel}
                  <span className="sr-only">{` for ${product.name}`}</span>
                  <ArrowIcon />
                </Link>
              </div>
            </article>
          </li>
        ))}
      </ul>
    </section>
  )
}
