import { useContext, useRef } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'
import AboutNodes from '../AboutNodes'
import { ABOUT_OPERATING, ABOUT_PRINCIPLES } from '../aboutContent'
import useAboutStory from '../useAboutStory'

export default function OperatingIdea({ mode }) {
  const pageLevel = useContext(HeadingLevelContext)
  const Heading = pageLevel === 2 ? 'h3' : 'h2'
  const CardHeading = pageLevel === 2 ? 'h4' : 'h3'
  const pinRef = useRef(null)
  const { lit } = useAboutStory({ pinRef, mode })
  const reduced = mode === 'reduced'

  return (
    <section
      id="section-6.2"
      className="about-operate"
      aria-labelledby="section-6.2-title"
    >
      <div ref={pinRef} className="about-operate-pin">
        <div className="about-operate-intro">
          <div className="about-operate-copy">
            <p className="about-kicker">{ABOUT_OPERATING.label}</p>
            <Heading id="section-6.2-title" className="about-section-title">
              {ABOUT_OPERATING.title}
            </Heading>
            <p className="about-lead">{ABOUT_OPERATING.body}</p>
          </div>
          <AboutNodes lit={lit} reduced={reduced} />
        </div>
        <ol className="about-cards">
          {ABOUT_PRINCIPLES.map((principle, index) => {
            const active = index < lit
            return (
              <li
                key={principle.id}
                className={`about-card${active ? ' is-lit' : ''}`}
              >
                <p className="about-card-index">
                  <span>{principle.index}</span>
                  <span aria-hidden="true"> / </span>
                  <span>{principle.kicker}</span>
                </p>
                <CardHeading className="about-card-title">
                  {principle.title}
                </CardHeading>
                <p className="about-card-body">{principle.body}</p>
              </li>
            )
          })}
        </ol>
      </div>
    </section>
  )
}
