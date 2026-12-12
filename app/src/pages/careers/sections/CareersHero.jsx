import { CAREERS_HERO, FORM_ID, PLACEHOLDERS, TALENT_NETWORK_URL } from '../careersContent'
import { ExternalIcon } from '../careersGlyphs'

function titleWords(text, accent) {
  const accentStart = text.lastIndexOf(accent)
  let offset = 0

  return text.split(' ').map((word) => {
    const start = text.indexOf(word, offset)
    offset = start + word.length
    return { word, accent: accentStart !== -1 && start >= accentStart }
  })
}

function goToForm() {
  const form = document.getElementById(FORM_ID)
  if (!form) return
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  form.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' })
  form.querySelector('input')?.focus({ preventScroll: true })
}

export default function CareersHero({ Title }) {
  const { label, title, accent, body, cta } = CAREERS_HERO
  const words = titleWords(title, accent)

  return (
    <section className="careers-hero" aria-labelledby="careers-title">
      <div className="careers-hero-glow" aria-hidden="true" />
      <div className="careers-hero-copy">
        <p className="careers-label">{label}</p>
        <Title id="careers-title" className="careers-hero-title">
          {words.map(({ word, accent: isAccent }, index) => (
            <span key={`${word}-${index}`}>
              <span
                className={`careers-word${isAccent ? ' careers-accent' : ''}`}
                style={{ '--i': index }}
              >
                {word}
              </span>
              {index < words.length - 1 ? ' ' : null}
            </span>
          ))}
        </Title>
        <p className="careers-hero-body">{body}</p>
        {TALENT_NETWORK_URL ? (
          <a
            className="careers-btn careers-btn-primary"
            href={TALENT_NETWORK_URL}
            target="_blank"
            rel="noopener noreferrer"
          >
            {cta}
            <span className="careers-btn-arrow">
              <ExternalIcon />
            </span>
            <span className="careers-sr-only"> (opens in a new tab)</span>
          </a>
        ) : (
          <div className="careers-cta-block">
            <button
              type="button"
              className="careers-btn careers-btn-primary"
              aria-describedby="careers-network-placeholder"
              onClick={goToForm}
            >
              {cta}
              <span className="careers-btn-arrow">
                <ExternalIcon />
              </span>
            </button>
            <p id="careers-network-placeholder" className="careers-placeholder">
              {PLACEHOLDERS.talentNetworkUrl}
            </p>
          </div>
        )}
      </div>
    </section>
  )
}
