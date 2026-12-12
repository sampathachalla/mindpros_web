import { useContext } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'
import { ABOUT_HERO } from '../aboutContent'

export default function AboutHero({ reduced }) {
  const pageLevel = useContext(HeadingLevelContext)
  const Title = pageLevel === 2 ? 'h2' : 'h1'

  return (
    <header
      id="section-6.1"
      className="about-hero"
      data-motion={reduced ? 'reduced' : 'ready'}
    >
      <div className="about-hero-atmosphere" aria-hidden="true" />
      <p className="about-kicker">{ABOUT_HERO.label}</p>
      <Title id="section-6.1-title" className="about-hero-title">
        {ABOUT_HERO.title}
      </Title>
      <p className="about-lead">{ABOUT_HERO.body}</p>
    </header>
  )
}
