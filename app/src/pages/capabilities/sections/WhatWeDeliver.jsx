import { useContext, useState } from 'react'
import { LayoutGroup, motion, useReducedMotion } from 'motion/react'
import { HeadingLevelContext } from '../../../components/PageHeading'
import { CAPABILITIES, WHAT_WE_DELIVER } from '../capabilitiesContent'
import CapabilityVisual from './CapabilityVisual'

export default function WhatWeDeliver({ reducedMotion }) {
  const pageLevel = useContext(HeadingLevelContext)
  const Heading = pageLevel === 2 ? 'h3' : 'h2'
  const ItemHeading = pageLevel === 2 ? 'h4' : 'h3'
  const prefersReduced = useReducedMotion()
  const reduce = Boolean(reducedMotion || prefersReduced)
  const [expandedId, setExpandedId] = useState(null)

  return (
    <section
      id="section-2.2"
      aria-labelledby="section-2.2-title"
      className="cap-deliver"
    >
      <span className="cap-keylight" aria-hidden="true" />
      <p className="cap-kicker">{WHAT_WE_DELIVER.label}</p>
      <Heading id="section-2.2-title" className="cap-section-heading">
        {WHAT_WE_DELIVER.heading}
      </Heading>
      <p className="cap-section-body">{WHAT_WE_DELIVER.description}</p>
      <LayoutGroup>
        <div
          className="cap-bento"
          onPointerMove={(event) => {
            if (reduce) return
            const tile = event.target.closest('.cap-tile')
            if (!tile) return
            const rect = tile.getBoundingClientRect()
            tile.style.setProperty('--mx', `${(((event.clientX - rect.left) / rect.width) * 100).toFixed(1)}%`)
            tile.style.setProperty('--my', `${(((event.clientY - rect.top) / rect.height) * 100).toFixed(1)}%`)
          }}
        >
          {CAPABILITIES.map((capability, index) => {
            const expanded = expandedId === capability.id
            const titleId = `${capability.id}-title`
            const detailsId = `${capability.id}-details`

            return (
              <motion.article
                key={capability.id}
                layout={!reduce}
                className={`cap-tile${expanded ? ' is-expanded' : ''}`}
                style={{ '--stagger': index }}
                aria-labelledby={titleId}
                onClick={(event) => {
                  if (event.target.closest('button')) return
                  setExpandedId((current) => (current === capability.id ? null : capability.id))
                }}
                transition={
                  reduce
                    ? { duration: 0 }
                    : { type: 'spring', stiffness: 380, damping: 34, mass: 0.8 }
                }
              >
                <div className="cap-tile-meta">
                  <span className="cap-tile-number">{capability.number}</span>
                  <button
                    type="button"
                    className="cap-tile-toggle cap-focus"
                    aria-expanded={expanded}
                    aria-controls={detailsId}
                    onClick={() =>
                      setExpandedId((current) => (current === capability.id ? null : capability.id))
                    }
                  >
                    <span className="cap-tile-indicator">{expanded ? 'Close' : 'Expand'}</span>
                  </button>
                </div>
                <p className="cap-tile-category">{capability.category}</p>
                <ItemHeading id={titleId} className="cap-tile-title">
                  {capability.title}
                </ItemHeading>
                <CapabilityVisual visual={capability.visual} active={expanded} />
                <div id={detailsId}>
                  <p className="cap-tile-description">{capability.description}</p>
                  <ul className="cap-tile-bullets">
                    {capability.bullets.map((bullet) => (
                      <li key={bullet}>{bullet}</li>
                    ))}
                  </ul>
                </div>
              </motion.article>
            )
          })}
        </div>
      </LayoutGroup>
    </section>
  )
}
