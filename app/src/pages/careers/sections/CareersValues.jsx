import { CAREERS_VALUES } from '../careersContent'

export default function CareersValues({ Heading, ItemHeading }) {
  const { label, title, values } = CAREERS_VALUES

  return (
    <section className="careers-band careers-values" aria-labelledby="careers-values-title">
      <div className="careers-inner careers-inner-wide">
        <header className="careers-reveal">
          <p className="careers-label">{label}</p>
          <Heading id="careers-values-title" className="careers-section-title">
            {title}
          </Heading>
        </header>
        <div className="careers-values-line" aria-hidden="true">
          <span />
        </div>
        <ol className="careers-grid careers-grid-4">
          {values.map((value, index) => (
            <li key={value.id} className="careers-card careers-card-reveal" style={{ '--i': index }}>
              <p className="careers-label careers-card-kicker">
                {value.index} / {value.kicker}
              </p>
              <ItemHeading className="careers-card-title">{value.title}</ItemHeading>
              <p className="careers-card-body">{value.body}</p>
            </li>
          ))}
        </ol>
      </div>
    </section>
  )
}
