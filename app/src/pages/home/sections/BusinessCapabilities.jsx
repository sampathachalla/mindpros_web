import { useContext, useRef } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'
import { HOME_CAPABILITIES } from './homeContent'
import useHomeReveal from './useHomeReveal'
import './home-sections.css'

function KineticTitle({ text, Title }) {
  const words = text.split(' ')

  return (
    <Title className="home-cap-title">
      <span className="sr-only">{text}</span>
      <span className="home-cap-title-visual" aria-hidden="true">
        {words.map((word, index) => (
          <span key={`${word}-${index}`} className="home-word" style={{ '--word': index }}>
            {word}
          </span>
        ))}
      </span>
    </Title>
  )
}

export default function BusinessCapabilities() {
  const pageLevel = useContext(HeadingLevelContext)
  const Title = pageLevel === 2 ? 'h3' : 'h2'
  const ItemTitle = pageLevel === 2 ? 'h4' : 'h3'
  const sectionRef = useRef(null)
  const { revealed, reducedMotion } = useHomeReveal(sectionRef)

  return (
    <section
      ref={sectionRef}
      id="section-1.7"
      aria-labelledby="section-1.7-title"
      className="home-capabilities"
      data-motion={reducedMotion ? 'reduced' : 'ready'}
      data-revealed={revealed ? 'true' : 'false'}
    >
      <Title id="section-1.7-title" className="sr-only">
        Capabilities
      </Title>
      <ol className="home-cap-list">
        {HOME_CAPABILITIES.map((item, index) => (
          <li key={item.name} className="home-cap-item" style={{ '--stagger': index }}>
            <div className="home-cap-index">
              <span className="home-cap-number" aria-hidden="true">
                {item.number}
              </span>
              <p className="home-cap-name">{item.name}</p>
            </div>
            <div className="home-cap-body">
              <KineticTitle text={item.title} Title={ItemTitle} />
              <p className="home-cap-copy">{item.description}</p>
            </div>
          </li>
        ))}
      </ol>
    </section>
  )
}
