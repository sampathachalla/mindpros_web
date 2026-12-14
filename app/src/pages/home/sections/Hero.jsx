import { Fragment, useContext } from 'react'
import { Link } from 'react-router-dom'
import { HeadingLevelContext } from '../../../components/PageHeading'
import HeroBoard from './hero/HeroBoard'
import './hero-intro.css'

// Company name, split so "PROS" can carry the accent.
const BRAND = [
  { text: 'Mind', accent: false },
  { text: 'PROS', accent: true },
]

// Kinetic brand letters. Screen readers get the sr-only name instead of
// letter-by-letter spans; --c staggers the reveal across the whole word.
function Letters({ parts }) {
  let count = 0
  return (
    <span className="hi-letters" aria-hidden="true">
      {parts.map((part) =>
        [...part.text].map((char) => {
          const index = count++
          return (
            <span
              key={`${char}-${index}`}
              className={`hi-letter${part.accent ? ' hi-letter-accent' : ''}`}
              style={{ '--c': index }}
            >
              {char}
            </span>
          )
        }),
      )}
    </span>
  )
}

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

export default function Hero() {
  const pageLevel = useContext(HeadingLevelContext)
  const TitleTag = pageLevel === 2 ? 'h3' : 'h2'
  const titleId = 'section-1.1-title'

  return (
    <section
      id="section-1.1"
      aria-labelledby={titleId}
      className="hero-section relative isolate -mx-6 -mt-12 grid min-w-0 overflow-hidden lg:-mx-12 lg:min-h-[min(100svh,46rem)] lg:grid-cols-2 2xl:-mx-20"
    >
      {/* On wide screens the PCB board (HeroBoard) is the background of the whole
          hero; this column sits on top with a scrim that keeps the copy readable. */}
      <div className="hero-box-left hi-stage relative z-10 flex min-w-0 flex-col justify-center bg-gradient-to-br from-[#030a1c] to-[#061633] px-6 py-12 sm:px-12 lg:bg-[linear-gradient(90deg,rgb(3_9_26/0.98)_0%,rgb(3_9_26/0.95)_60%,rgb(3_9_26/0.7)_85%,rgb(3_9_26/0)_100%)] lg:px-8 lg:py-16 xl:px-10">
        <div className="hi-card">
          <p className="hi-kicker">
            <span className="hi-kicker-line" aria-hidden="true" />
            <span className="hi-kicker-text">
              Enterprise <span className="hi-kicker-sep" aria-hidden="true">·</span>
              <span className="sr-only">and</span> Public Sector
            </span>
          </p>

          <TitleTag id={titleId} className="hi-brand">
            <span className="sr-only">MindPROS</span>
            <Letters parts={BRAND} />
          </TitleTag>
          <span className="hi-brand-rule" aria-hidden="true" />

          <p className="hi-title">
            <span className="hi-line">
              <Words text="Technology that" />
            </span>{' '}
            <span className="hi-line">
              <Words text="earns its place." start={2} accent />
            </span>
          </p>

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

      <HeroBoard />
    </section>
  )
}
