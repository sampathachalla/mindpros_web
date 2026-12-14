import { Fragment, useContext } from 'react'
import { Link } from 'react-router-dom'
import { HeadingLevelContext } from '../../../components/PageHeading'
import './hero-intro.css'

// Each word sits in a mask so it can rise into view; --i staggers the reveal.
function Words({ text, start = 0, accent = false }) {
  return text.split(' ').map((word, index) => (
    <Fragment key={`${word}-${start + index}`}>
      <span className="hi-mask">
        <span className={`hi-word${accent ? ' hi-accent' : ''}`} style={{ '--i': start + index }}>
          {word}
        </span>
      </span>{' '}
    </Fragment>
  ))
}

// Hero: two boxes. The left box (half the screen width) holds the intro copy;
// the right box is an empty stage for the visual.
export default function Hero() {
  const pageLevel = useContext(HeadingLevelContext)
  const TitleTag = pageLevel === 2 ? 'h3' : 'h2'
  const titleId = 'section-1.1-title'

  return (
    // Negative margins cancel <main>'s px-6 py-12 lg:px-12 2xl:px-20 so the
    // boxes run full-bleed and the left one is exactly 50% of the screen.
    <section
      id="section-1.1"
      aria-labelledby={titleId}
      className="hero-section -mx-6 -mt-12 grid min-h-[min(100svh,52rem)] md:grid-cols-2 lg:-mx-12 2xl:-mx-20"
    >
      <div className="hero-box-left hi-stage flex flex-col justify-center border border-slate-700 bg-gradient-to-br from-[#06112b] to-[#0b2147] px-6 py-16 sm:px-12 lg:px-14 xl:px-20">
        <div className="hi-card">
          <span className="hi-orb hi-orb-a" aria-hidden="true" />
          <span className="hi-orb hi-orb-b" aria-hidden="true" />

          <p className="hi-kicker">
            <span className="hi-dot" aria-hidden="true" />
            MindPROS Inc. — Enterprise + Public Sector
          </p>

          <TitleTag id={titleId} className="hi-title">
            <span className="hi-line">
              <Words text="Technology that" />
            </span>
            <span className="hi-line">
              <Words text="earns its place." start={2} accent />
            </span>
          </TitleTag>

          <p className="hi-lede">
            Build the team, system, or infrastructure your mission requires — without adding
            unnecessary complexity.
          </p>

          <p className="hi-body">
            MindPROS brings talent, product engineering, AI, program delivery, and data-center
            operations together under one accountable partner.
          </p>

          <div className="hi-actions">
            <Link to={{ pathname: '/', hash: '#section-2' }} className="hi-btn hi-btn-primary">
              Explore capabilities
              <span className="hi-arrow" aria-hidden="true">↗</span>
            </Link>
            <Link to={{ pathname: '/', hash: '#section-9' }} className="hi-btn hi-btn-ghost">
              Discuss a project
              <span className="hi-arrow" aria-hidden="true">→</span>
            </Link>
          </div>
        </div>
      </div>

      <div
        className="hero-box-right min-h-80 border border-slate-700 bg-slate-900/60"
        aria-hidden="true"
      />
    </section>
  )
}
