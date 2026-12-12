import { useContext, useRef } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'
import { HOME_SERVICES } from './homeContent'
import useHomeReveal from './useHomeReveal'
import './home-sections.css'

export default function ServicesOverview() {
  const pageLevel = useContext(HeadingLevelContext)
  const Title = pageLevel === 2 ? 'h3' : 'h2'
  const sectionRef = useRef(null)
  const { revealed, reducedMotion } = useHomeReveal(sectionRef)

  return (
    <section
      ref={sectionRef}
      id="section-1.4"
      aria-labelledby="section-1.4-title"
      className="home-services"
      data-motion={reducedMotion ? 'reduced' : 'ready'}
      data-revealed={revealed ? 'true' : 'false'}
    >
      <Title id="section-1.4-title" className="sr-only">
        Services
      </Title>
      <ul className="home-service-grid">
        {HOME_SERVICES.map((name, index) => (
          <li key={name} className="home-service-cell" style={{ '--stagger': index }}>
            <span className="home-service-rule" aria-hidden="true" />
            <span className="home-service-name">{name}</span>
          </li>
        ))}
      </ul>
    </section>
  )
}
