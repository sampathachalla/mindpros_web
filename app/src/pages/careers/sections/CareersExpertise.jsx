import { CAREERS_EXPERTISE } from '../careersContent'
import { ExpertiseIcon } from '../careersGlyphs'

export default function CareersExpertise({ Heading, ItemHeading }) {
  const { label, title, areas } = CAREERS_EXPERTISE

  return (
    <section className="careers-band" aria-labelledby="careers-expertise-title">
      <div className="careers-inner careers-inner-wide">
        <header className="careers-reveal">
          <p className="careers-label">{label}</p>
          <Heading id="careers-expertise-title" className="careers-section-title">
            {title}
          </Heading>
        </header>
        <ul className="careers-grid careers-grid-3">
          {areas.map((area, index) => (
            <li key={area.id} className="careers-card careers-card-reveal" style={{ '--i': index }}>
              <div className="careers-card-top">
                <ExpertiseIcon name={area.icon} />
                <span className="careers-card-index" aria-hidden="true">
                  {area.index}
                </span>
              </div>
              <ItemHeading className="careers-card-title">{area.title}</ItemHeading>
              <p className="careers-card-tags">{area.tags.join(' · ')}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}
