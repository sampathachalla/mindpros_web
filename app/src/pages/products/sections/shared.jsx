import { useContext } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'

export function useHeadingTags() {
  const nested = useContext(HeadingLevelContext) === 2
  return {
    PageTag: nested ? 'h2' : 'h1',
    SectionTag: nested ? 'h3' : 'h2',
    ItemTag: nested ? 'h4' : 'h3',
  }
}

export function KineticText({ parts, accentIndex = 1, breakAfter = false }) {
  const lines = parts.map((part) => part.trim().split(' '))
  const offsets = lines.map((_, lineIndex) =>
    lines.slice(0, lineIndex).reduce((total, words) => total + words.length, 0),
  )

  return (
    <>
      <span className="sr-only">{parts.map((part) => part.trim()).join(' ')}</span>
      <span className="pk-visual" aria-hidden="true">
        {lines.map((words, lineIndex) => (
          <span
            key={parts[lineIndex]}
            className={`pk-line${lineIndex === accentIndex ? ' pk-accent' : ''}${breakAfter ? ' pk-block' : ''}`}
          >
            {words.map((word, wordIndex) => {
              const index = offsets[lineIndex] + wordIndex
              return (
                <span key={`${word}-${index}`} className="pk-word" style={{ '--word': index }}>
                  {word}
                </span>
              )
            })}
          </span>
        ))}
      </span>
    </>
  )
}

export function ArrowIcon({ direction = 'right' }) {
  return (
    <svg
      className={`pk-arrow pk-arrow-${direction}`}
      viewBox="0 0 16 16"
      aria-hidden="true"
      focusable="false"
    >
      <path d="M3 8h10M9 4l4 4-4 4" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

export function SectionIntro({ label, headline, description, SectionTag, revealed, className = '' }) {
  return (
    <header className={`pk-intro ${className}`.trim()} data-revealed={revealed ? 'true' : 'false'}>
      <p className="pk-eyebrow">{label}</p>
      <SectionTag className="pk-section-title">
        <KineticText parts={headline} />
      </SectionTag>
      <span className="pk-rule" aria-hidden="true" />
      {description ? <p className="pk-intro-copy">{description}</p> : null}
    </header>
  )
}
