import { useContext, useRef } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { HeadingLevelContext } from '../../components/PageHeading'
import InsightsField from './InsightsField'
import {
  INSIGHTS_HERO,
  PERSPECTIVES,
  PERSPECTIVES_ID,
  PERSPECTIVES_INTRO,
  PERSPECTIVES_TITLE_ID,
} from './insightsContent'
import useInsightsMotion from './useInsightsMotion'
import './insights.css'

function InsightsHeading({ level, children, ...props }) {
  const tag = Math.min(6, Math.max(1, level))
  if (tag === 1) return <h1 {...props}>{children}</h1>
  if (tag === 2) return <h2 {...props}>{children}</h2>
  if (tag === 3) return <h3 {...props}>{children}</h3>
  if (tag === 4) return <h4 {...props}>{children}</h4>
  if (tag === 5) return <h5 {...props}>{children}</h5>
  return <h6 {...props}>{children}</h6>
}

function explorePerspectives(event) {
  if (
    event.metaKey
    || event.ctrlKey
    || event.shiftKey
    || event.altKey
    || event.button !== 0
  ) {
    return
  }

  const block = document.getElementById(PERSPECTIVES_ID)
  const heading = document.getElementById(PERSPECTIVES_TITLE_ID)
  if (!block || !heading) return

  event.preventDefault()
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  block.scrollIntoView({
    behavior: reduce ? 'auto' : 'smooth',
    block: 'start',
  })
  heading.focus({ preventScroll: true })
}

export default function InsightsPage() {
  const pageLevel = useContext(HeadingLevelContext)
  const { pathname } = useLocation()
  const standalone = pathname === '/insights'
  const heroRef = useRef(null)
  const gridRef = useRef(null)
  const {
    mode,
    heroIn,
    near,
    progressRef,
    requestFrame,
  } = useInsightsMotion({ heroRef, gridRef })

  const showField = near

  return (
    <div
      className={`insights-page${standalone ? ' is-standalone' : ''}`}
      data-mode={mode}
      data-hero={heroIn ? 'in' : 'off'}
      data-stage={showField ? 'live' : 'off'}
    >
      <section className="insights-hero" aria-labelledby="insights-hero-title" ref={heroRef}>
        <div className="insights-hero-grid" aria-hidden="true" />
        <div className="insights-hero-spot" aria-hidden="true" />
        {showField ? (
          <div className="insights-field" aria-hidden="true">
            <InsightsField progressRef={progressRef} requestFrame={requestFrame} />
          </div>
        ) : null}
        <div className="insights-hero-copy">
          <p className="insights-label">{INSIGHTS_HERO.label}</p>
          <InsightsHeading level={pageLevel} id="insights-hero-title" className="insights-hero-title">
            <span className="insights-sr">{INSIGHTS_HERO.title}</span>
            <span aria-hidden="true">
              {INSIGHTS_HERO.words.map((word, index) => (
                <span
                  key={word.text}
                  className={`insights-word${word.accent ? ' is-accent' : ''}`}
                  style={{ '--i': index }}
                  aria-hidden="true"
                >
                  {word.text}
                </span>
              ))}
            </span>
          </InsightsHeading>
          <p className="insights-body">{INSIGHTS_HERO.body}</p>
          <a className="insights-action" href={`#${PERSPECTIVES_ID}`} onClick={explorePerspectives}>
            {INSIGHTS_HERO.action}
          </a>
        </div>
      </section>

      <section
        id={PERSPECTIVES_ID}
        className="insights-perspectives"
        aria-labelledby={PERSPECTIVES_TITLE_ID}
      >
        <div className="insights-perspectives-inner">
          <p className="insights-label">{PERSPECTIVES_INTRO.label}</p>
          <InsightsHeading
            level={pageLevel + 1}
            id={PERSPECTIVES_TITLE_ID}
            tabIndex={-1}
            className="insights-section-title"
          >
            {PERSPECTIVES_INTRO.title}
          </InsightsHeading>
          <p className="insights-body">{PERSPECTIVES_INTRO.body}</p>
          <div className="insights-grid" ref={gridRef}>
            {PERSPECTIVES.map((item, index) => (
              <article
                key={item.id}
                className="insights-card"
                style={{ '--card': index }}
                aria-labelledby={`${item.id}-title`}
              >
                <p className="insights-index">
                  <span>{item.index}</span>
                  <span>{item.kicker}</span>
                </p>
                <InsightsHeading
                  level={pageLevel + 2}
                  id={`${item.id}-title`}
                  className="insights-card-title"
                >
                  {item.title}
                </InsightsHeading>
                <p className="insights-card-body">{item.body}</p>
                <ul className="insights-points">
                  {item.points.map((point) => (
                    <li key={point}>{point}</li>
                  ))}
                </ul>
                <Link className="insights-link" to={item.to}>
                  {item.linkLabel}
                </Link>
              </article>
            ))}
          </div>
        </div>
      </section>
    </div>
  )
}
