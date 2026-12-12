import { CAREERS_CONNECT } from '../careersContent'

export default function CareersConnect({ Heading }) {
  const { label, title, paragraphs } = CAREERS_CONNECT

  return (
    <section className="careers-band careers-connect" aria-labelledby="careers-connect-title">
      <div className="careers-inner careers-split careers-reveal">
        <div>
          <p className="careers-label">{label}</p>
          <Heading id="careers-connect-title" className="careers-section-title">
            {title}
          </Heading>
        </div>
        <div className="careers-connect-copy">
          {paragraphs.map((text) => (
            <p key={text}>{text}</p>
          ))}
        </div>
      </div>
    </section>
  )
}
