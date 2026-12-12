import { useRef } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useGSAP } from '@gsap/react'
import ProductLogo3D from '../ProductLogo3D'
import { PRODUCTS, PRODUCTS_HERO, PRODUCTS_OVERVIEW } from '../productsContent'
import { useReveal } from '../useProductsMotion'
import { ArrowIcon, KineticText, useHeadingTags } from './shared'

gsap.registerPlugin(ScrollTrigger, useGSAP)

const PLATE_LAYOUT = [
  { x: '6%', y: '14%', depth: 0.9, turn: -16 },
  { x: '74%', y: '8%', depth: 0.55, turn: 14 },
  { x: '82%', y: '58%', depth: 1.1, turn: 18 },
  { x: '2%', y: '64%', depth: 0.7, turn: -12 },
  { x: '42%', y: '80%', depth: 0.4, turn: 6 },
]

export default function ProductsHero() {
  const { PageTag } = useHeadingTags()
  const rootRef = useRef(null)
  const { revealed, reducedMotion } = useReveal(rootRef, { threshold: 0.1 })

  useGSAP(
    () => {
      if (reducedMotion) return
      gsap.utils.toArray('.ph-plate').forEach((plate) => {
        const depth = Number(plate.dataset.depth) || 0.5
        gsap.to(plate, {
          yPercent: -60 * depth,
          rotate: `+=${depth * 6}`,
          ease: 'none',
          scrollTrigger: {
            trigger: rootRef.current,
            start: 'top bottom',
            end: 'bottom top',
            scrub: 0.6,
          },
        })
      })
    },
    { scope: rootRef, dependencies: [reducedMotion], revertOnUpdate: true },
  )

  return (
    <section
      ref={rootRef}
      className="ph-root"
      aria-labelledby="products-hero-title"
      data-revealed={revealed ? 'true' : 'false'}
      data-motion={reducedMotion ? 'reduced' : 'ready'}
    >
      <div className="ph-atmosphere" aria-hidden="true">
        <span className="ph-glow" />
        {PRODUCTS.map((product, index) => {
          const layout = PLATE_LAYOUT[index]
          return (
            <div
              key={product.id}
              className="ph-plate"
              data-depth={layout.depth}
              style={{
                left: layout.x,
                top: layout.y,
                '--plate-turn': `${layout.turn}deg`,
                '--plate-delay': `${0.5 + index * 0.12}s`,
                '--plate-scale': 0.55 + layout.depth * 0.25,
              }}
            >
              <ProductLogo3D logo={product.logo} name={product.name} size="sm" />
            </div>
          )
        })}
      </div>

      <div className="ph-copy">
        <p className="pk-eyebrow">{PRODUCTS_HERO.label}</p>
        <PageTag id="products-hero-title" className="ph-title">
          <KineticText parts={PRODUCTS_HERO.lines} breakAfter />
        </PageTag>
        <p className="ph-description">{PRODUCTS_HERO.description}</p>
        <a className="ph-cta" href={`#${PRODUCTS_OVERVIEW.id}`}>
          {PRODUCTS_HERO.cta}
          <ArrowIcon direction="down" />
        </a>
      </div>
    </section>
  )
}
