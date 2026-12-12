import { useRef } from 'react'
import { ArrowIcon, useHeadingTags } from '../../products/sections/shared'
import { useReveal, useTilt } from '../../products/useProductsMotion'
import { FIRST_MESSAGE, INFO_EMAIL, mailtoHref } from '../contactContent'
import ContactIcon from './ContactIcon'

const draftHref = mailtoHref(INFO_EMAIL, {
  subject: 'Inquiry',
  body: FIRST_MESSAGE.items.map((item) => `${item}:\n\n`).join('\n'),
})

export default function FirstMessage() {
  const { SectionTag, ItemTag } = useHeadingTags()
  const rootRef = useRef(null)
  const { revealed, reducedMotion } = useReveal(rootRef, { threshold: 0.2 })
  const tilt = useTilt(reducedMotion)

  return (
    <section
      ref={rootRef}
      className="cm-root"
      aria-labelledby="contact-first-message-title"
      data-revealed={revealed ? 'true' : 'false'}
      data-motion={reducedMotion ? 'reduced' : 'ready'}
    >
      <div className="cm-copy">
        <p className="pk-eyebrow">{FIRST_MESSAGE.label}</p>
        <SectionTag id="contact-first-message-title" className="cm-title">
          {FIRST_MESSAGE.headline}
        </SectionTag>
        <p className="cm-description">{FIRST_MESSAGE.description}</p>
        <ol className="cm-list">
          {FIRST_MESSAGE.items.map((item, index) => (
            <li key={item} className="cm-item" style={{ '--stagger': index }}>
              <span className="cm-number" aria-hidden="true">
                {String(index + 1).padStart(2, '0')}
              </span>
              <span className="cm-text">{item}</span>
              <span className="cm-line" aria-hidden="true" />
            </li>
          ))}
        </ol>
      </div>

      <aside
        className="cm-panel"
        aria-labelledby="contact-draft-title"
        onPointerMove={tilt.onPointerMove}
        onPointerLeave={tilt.onPointerLeave}
      >
        <span className="po-light" aria-hidden="true" />
        <span className="cm-panel-icon">
          <ContactIcon name="edit" />
        </span>
        <p className="pk-eyebrow">{FIRST_MESSAGE.panel.label}</p>
        <ItemTag id="contact-draft-title" className="cm-panel-title">
          {FIRST_MESSAGE.panel.headline}
        </ItemTag>
        <p className="cm-panel-copy">{FIRST_MESSAGE.panel.description}</p>
        <a className="cm-panel-cta" href={draftHref}>
          {FIRST_MESSAGE.panel.cta}
          <ArrowIcon />
        </a>
      </aside>
    </section>
  )
}
