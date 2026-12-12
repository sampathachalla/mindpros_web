import { useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useGSAP } from '@gsap/react'
import ProductLogo3D from '../ProductLogo3D'
import {
  ACCELERATOR_STORY,
  CONTACT_TARGET,
  PRODUCTS,
  PRODUCTS_OVERVIEW,
  productAnchor,
} from '../productsContent'
import { useReveal, useStoryMode } from '../useProductsMotion'
import { ArrowIcon, SectionIntro, useHeadingTags } from './shared'

gsap.registerPlugin(ScrollTrigger, useGSAP)

function StoryStage({ activeIndex, onSelect }) {
  return (
    <div className="pst-stage">
      <div className="pst-stage-inner">
        <span className="pst-orbit" aria-hidden="true" />
        <span className="pst-floor" aria-hidden="true" />
        <div className="pst-plates">
          {PRODUCTS.map((product, index) => {
            const offset = index - activeIndex
            const state = offset === 0 ? 'active' : offset < 0 ? 'past' : 'next'
            return (
              <div
                key={product.id}
                className="pst-plate"
                data-state={state}
                style={{ '--offset': offset }}
                aria-hidden={state === 'active' ? undefined : 'true'}
              >
                <ProductLogo3D logo={product.logo} name={product.name} size="lg" />
              </div>
            )
          })}
        </div>
        <p className="pst-stage-code" aria-hidden="true">
          {PRODUCTS[activeIndex].code}
        </p>
        <nav className="pst-dots" aria-label="Accelerators">
          {PRODUCTS.map((product, index) => (
            <button
              key={product.id}
              type="button"
              className="pst-dot"
              aria-current={index === activeIndex ? 'step' : undefined}
              aria-label={product.name}
              onClick={() => onSelect(index)}
            >
              <span aria-hidden="true" />
            </button>
          ))}
        </nav>
      </div>
    </div>
  )
}

function Chapter({ product, index, ItemTag, showPlate, active }) {
  return (
    <article
      id={productAnchor(product.id)}
      className="pst-chapter"
      data-index={index}
      data-active={active ? 'true' : 'false'}
      aria-labelledby={`${product.id}-story-title`}
    >
      {showPlate ? (
        <div className="pst-chapter-plate">
          <ProductLogo3D logo={product.logo} name={product.name} size="md" />
        </div>
      ) : null}
      <div className="pst-chapter-copy">
        <p className="po-code">{product.code}</p>
        <ItemTag id={`${product.id}-story-title`} className="pst-name">
          {product.name}
        </ItemTag>
        <p className="pst-tagline">{product.tagline}</p>
        <p className="pst-text">{product.summary}</p>
        <p className="pst-text">{product.detail}</p>
        <p className="pst-about-label">{ACCELERATOR_STORY.aboutLabel}</p>
        {product.about.map((paragraph) => (
          <p key={paragraph.slice(0, 32)} className="pst-text pst-about">
            {paragraph}
          </p>
        ))}
        <Link className="pk-button" to={CONTACT_TARGET}>
          {PRODUCTS_OVERVIEW.walkthroughLabel}
          <span className="sr-only">{` for ${product.name}`}</span>
          <ArrowIcon />
        </Link>
      </div>
    </article>
  )
}

export default function AcceleratorStory() {
  const { SectionTag, ItemTag } = useHeadingTags()
  const mode = useStoryMode()
  const rootRef = useRef(null)
  const stageRef = useRef(null)
  const chaptersRef = useRef(null)
  const [activeIndex, setActiveIndex] = useState(0)
  const { revealed, reducedMotion } = useReveal(rootRef, { threshold: 0.08 })
  const cinematic = mode === 'cinematic'

  useGSAP(
    () => {
      if (!cinematic || !chaptersRef.current) return

      gsap.utils.toArray('.pst-chapter', chaptersRef.current).forEach((chapter, index) => {
        ScrollTrigger.create({
          trigger: chapter,
          start: 'top 55%',
          end: 'bottom 55%',
          onToggle: (self) => {
            if (self.isActive) setActiveIndex(index)
          },
        })
      })

      ScrollTrigger.create({
        trigger: chaptersRef.current,
        start: 'top center',
        end: 'bottom center',
        scrub: true,
        onUpdate: (self) => {
          stageRef.current?.style.setProperty('--story-progress', self.progress.toFixed(4))
        },
      })
    },
    { scope: rootRef, dependencies: [cinematic], revertOnUpdate: true },
  )

  const goToChapter = (index) => {
    const target = document.getElementById(productAnchor(PRODUCTS[index].id))
    target?.scrollIntoView({ behavior: reducedMotion ? 'auto' : 'smooth', block: 'center' })
  }

  return (
    <section
      ref={rootRef}
      className="pst-root"
      data-mode={mode}
      data-revealed={revealed ? 'true' : 'false'}
      data-motion={reducedMotion ? 'reduced' : 'ready'}
    >
      <SectionIntro
        label={ACCELERATOR_STORY.label}
        headline={ACCELERATOR_STORY.headline}
        SectionTag={SectionTag}
        revealed={revealed}
      />

      <div className="pst-layout">
        {cinematic ? (
          <div ref={stageRef} className="pst-stage-column">
            <StoryStage activeIndex={activeIndex} onSelect={goToChapter} />
          </div>
        ) : null}

        <div ref={chaptersRef} className="pst-chapters">
          {PRODUCTS.map((product, index) => (
            <Chapter
              key={product.id}
              product={product}
              index={index}
              ItemTag={ItemTag}
              showPlate={!cinematic}
              active={!cinematic || index === activeIndex}
            />
          ))}
        </div>
      </div>
    </section>
  )
}
