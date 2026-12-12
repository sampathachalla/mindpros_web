import { useContext } from 'react'
import { useLocation } from 'react-router-dom'
import { HeadingLevelContext } from '../../components/PageHeading'
import {
  GOV_ACT_I,
  GOV_ACT_II,
  GOV_ACT_III,
  GOV_CAPABILITIES,
  GOV_CREDENTIALS,
  GOV_DIR_URL_PLACEHOLDER,
  GOV_FINAL,
  GOV_HEADLINE_WORDS,
  GOV_HERO,
  GOV_STEPS,
} from './governmentContent'
import { GovernmentBuildingIcon } from './governmentGlyphs'
import './government.css'

function headingTag(pageLevel, offset) {
  const level = Math.min(6, pageLevel + offset)
  return `h${level}`
}

function AccentTitle({ text, accent }) {
  const index = text.lastIndexOf(accent)
  if (index === -1) return text
  return (
    <>
      {text.slice(0, index)}
      <span className="gov-accent">{accent}</span>
      {text.slice(index + accent.length)}
    </>
  )
}

function DirContractControl({ describedBy }) {
  return (
    <div className="gov-cta-block">
      <button
        type="button"
        className="gov-btn gov-btn-primary"
        aria-disabled="true"
        aria-describedby={describedBy}
      >
        View official contract{' '}
        <span className="gov-arrow">↗</span>
      </button>
      <p id={describedBy} className="gov-placeholder">
        {GOV_DIR_URL_PLACEHOLDER}
      </p>
    </div>
  )
}

function CapabilityTrack({ outlined, copyHidden }) {
  return (
    <div className={`gov-marquee-copy${outlined ? ' is-outlined' : ''}`} aria-hidden={copyHidden ? 'true' : undefined}>
      {GOV_CAPABILITIES.map((item) => (
        <span key={`${outlined ? 'out' : 'solid'}-${copyHidden ? 'dup' : 'src'}-${item}`} className="gov-marquee-item">
          {item}
          <span className="gov-marquee-sep" aria-hidden="true">
            ·
          </span>
        </span>
      ))}
    </div>
  )
}

function CapabilityMarquee({ reverse, outlined }) {
  return (
    <div
      className={`gov-marquee${reverse ? ' is-reverse' : ''}${outlined ? ' is-outlined' : ''}`}
      aria-hidden={outlined ? 'true' : undefined}
    >
      <div className="gov-marquee-track">
        <CapabilityTrack outlined={outlined} copyHidden={Boolean(outlined)} />
        <CapabilityTrack outlined={outlined} copyHidden />
      </div>
    </div>
  )
}

export default function GovernmentPage() {
  const pageLevel = useContext(HeadingLevelContext)
  const { pathname } = useLocation()
  const standalone = pathname === '/government'
  const Title = headingTag(pageLevel, 0)
  const ActTitle = headingTag(pageLevel, 1)
  const StepTitle = headingTag(pageLevel, 2)

  const exploreContract = () => {
    const target = document.getElementById('government-act-i')
    if (!target) return
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    target.scrollIntoView({
      behavior: reduce ? 'auto' : 'smooth',
      block: 'start',
    })
    const heading = document.getElementById('government-act-i-title')
    heading?.focus({ preventScroll: true })
  }

  return (
    <div className={`gov-page${standalone ? ' is-standalone' : ' is-embedded'}`}>
      <div className="gov-progress" aria-hidden="true">
        <div className="gov-progress-fill" />
      </div>

      <article className="gov-stage">
        <section className="gov-hero" aria-labelledby="government-title">
          <div className="gov-hero-grid" aria-hidden="true" />
          <div className="gov-hero-spot" aria-hidden="true" />

          <div className="gov-letterbox gov-letterbox-top">
            <p className="gov-scene-label">{GOV_HERO.letterbox.left}</p>
            <p className="gov-scene-label">{GOV_HERO.letterbox.center}</p>
            <p className="gov-scene-label">{GOV_HERO.letterbox.right}</p>
          </div>

          <div className="gov-hero-copy">
            <p className="gov-eyebrow">{GOV_HERO.eyebrow}</p>
            <Title id="government-title" className="gov-hero-title">
              {GOV_HEADLINE_WORDS.map((word, index) => (
                <span key={word.text}>
                  <span
                    className={`gov-word${word.accent ? ' gov-accent' : ''}`}
                    style={{ '--i': index }}
                  >
                    {word.text}
                  </span>
                  {index < GOV_HEADLINE_WORDS.length - 1 ? ' ' : null}
                </span>
              ))}
            </Title>
            <p className="gov-hero-body">{GOV_HERO.paragraph}</p>
            <button type="button" className="gov-btn gov-btn-ghost" onClick={exploreContract}>
              Explore our contract{' '}
              <span className="gov-arrow gov-arrow-down">↓</span>
            </button>
          </div>

          <div className="gov-letterbox gov-letterbox-bottom" aria-hidden="true">
            <p className="gov-scene-label">{GOV_HERO.letterbox.center}</p>
          </div>

          <p className="gov-hero-scene-static">
            <span>{GOV_HERO.letterbox.left}</span>
            <span>{GOV_HERO.letterbox.center}</span>
            <span>{GOV_HERO.letterbox.right}</span>
          </p>
        </section>

        <section
          id="government-act-i"
          className="gov-act gov-act-i"
          aria-labelledby="government-act-i-title"
        >
          <p className="gov-giant" aria-hidden="true">
            {GOV_ACT_I.giant}
          </p>
          <div className="gov-act-inner gov-reveal">
            <p className="gov-kicker">{GOV_ACT_I.kicker}</p>
            <ActTitle id="government-act-i-title" className="gov-act-title" tabIndex={-1}>
              <AccentTitle text={GOV_ACT_I.title} accent={GOV_ACT_I.accent} />
            </ActTitle>
            <p className="gov-subline">{GOV_ACT_I.subline}</p>

            <div className="gov-contract-wrap">
              <div className="gov-contract">
                <div className="gov-contract-left">
                  <p className="gov-contract-agency">{GOV_ACT_I.agency}</p>
                  <GovernmentBuildingIcon />
                  <p className="gov-contract-number">{GOV_ACT_I.number}</p>
                  <p className="gov-contract-name">{GOV_ACT_I.name}</p>
                  <p className="gov-contract-status">
                    <span className="gov-pulse" aria-hidden="true" />
                    {GOV_ACT_I.status}
                  </p>
                </div>
                <div className="gov-contract-right">
                  <StepTitle className="gov-contract-heading">{GOV_ACT_I.heading}</StepTitle>
                  <p>{GOV_ACT_I.paragraph1}</p>
                  <p>{GOV_ACT_I.paragraph2}</p>
                  <DirContractControl describedBy="gov-dir-url-act-i" />
                  <p className="gov-fine">{GOV_ACT_I.finePrint}</p>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="gov-act gov-act-ii" aria-labelledby="government-act-ii-title">
          <div className="gov-act-inner gov-reveal">
            <p className="gov-kicker">{GOV_ACT_II.kicker}</p>
            <ActTitle id="government-act-ii-title" className="gov-act-title">
              <AccentTitle text={GOV_ACT_II.title} accent={GOV_ACT_II.accent} />
            </ActTitle>
            <p className="gov-subline">{GOV_ACT_II.subline}</p>
            <ul className="gov-legend">
              <li>
                <span className="gov-legend-swatch is-verified" aria-hidden="true" />
                {GOV_ACT_II.legendVerified}
              </li>
              <li>
                <span className="gov-legend-swatch is-review" aria-hidden="true" />
                {GOV_ACT_II.legendReview}
              </li>
            </ul>
            <div className="gov-bento">
              {GOV_CREDENTIALS.map((tile) => (
                <article
                  key={tile.id}
                  className={`gov-tile gov-tile-${tile.span} gov-reveal`}
                >
                  <p className="gov-tile-label">{tile.label}</p>
                  <p className="gov-tile-value">{tile.value}</p>
                  <p className="gov-tile-detail">{tile.detail}</p>
                  <p className={`gov-status is-${tile.tone}`}>{tile.status}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section className="gov-act gov-act-iii" aria-labelledby="government-act-iii-title">
          <div className="gov-act-inner">
            <div className="gov-reveal">
              <p className="gov-kicker">{GOV_ACT_III.kicker}</p>
              <ActTitle id="government-act-iii-title" className="gov-act-title">
                <AccentTitle text={GOV_ACT_III.title} accent={GOV_ACT_III.accent} />
              </ActTitle>
              <p className="gov-subline">{GOV_ACT_III.subline}</p>
            </div>
            <ol className="gov-timeline">
              <span className="gov-timeline-rail" aria-hidden="true">
                <span className="gov-timeline-fill" />
              </span>
              {GOV_STEPS.map((step) => (
                <li key={step.id} className="gov-step gov-reveal">
                  <p className="gov-step-index">
                    {step.index} {step.name}
                  </p>
                  <StepTitle className="gov-step-title">{step.title}</StepTitle>
                  <p className="gov-step-body">{step.body}</p>
                </li>
              ))}
            </ol>
          </div>
        </section>

        <section className="gov-capabilities" aria-label="Capabilities">
          <p className="gov-capabilities-static">
            {GOV_CAPABILITIES.join(' · ')}
          </p>
          <CapabilityMarquee />
          <CapabilityMarquee reverse outlined />
        </section>

        <section className="gov-final gov-reveal" aria-labelledby="government-final-title">
          <p className="gov-kicker">{GOV_FINAL.label}</p>
          <ActTitle id="government-final-title" className="gov-final-title">
            <AccentTitle text={GOV_FINAL.title} accent={GOV_FINAL.accent} />
          </ActTitle>
          <p className="gov-final-body">{GOV_FINAL.paragraph}</p>
          <div className="gov-final-actions">
            <DirContractControl describedBy="gov-dir-url-final" />
            <button type="button" className="gov-btn gov-btn-ghost" aria-disabled="true">
              {GOV_FINAL.contactCta}
            </button>
          </div>
          <p className="gov-final-footer">{GOV_FINAL.footer}</p>
        </section>
      </article>
    </div>
  )
}
