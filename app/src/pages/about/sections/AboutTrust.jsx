import { useContext } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'
import { ABOUT_LOGOS, ABOUT_TRUST } from '../aboutContent'

export default function AboutTrust() {
  const pageLevel = useContext(HeadingLevelContext)
  const Heading = pageLevel === 2 ? 'h3' : 'h2'

  return (
    <section
      id="section-6.4"
      className="about-trust"
      aria-labelledby="section-6.4-title"
    >
      <p className="about-kicker">{ABOUT_TRUST.label}</p>
      <Heading id="section-6.4-title" className="about-section-title">
        {ABOUT_TRUST.title}
      </Heading>
      <p className="about-note">{ABOUT_TRUST.note}</p>
      <ul className="about-logos" aria-label="Organizations">
        {ABOUT_LOGOS.map((logo) => (
          <li key={logo.id} className="about-logo">
            <img src={logo.src} alt={logo.name} loading="lazy" decoding="async" />
          </li>
        ))}
      </ul>
    </section>
  )
}
