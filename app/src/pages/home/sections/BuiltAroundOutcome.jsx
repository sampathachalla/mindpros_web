import { useContext, useRef } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'
import {
  OUTCOME_CARDS,
  OUTCOME_HEADLINE_WORDS,
  OUTCOME_INTRO,
} from './outcomeContent'
import OutcomeVisual from './OutcomeVisuals'
import useOutcomeStory from './useOutcomeStory'
import './built-around-outcome.css'

const HEADLINE_LINES = [[0, 1, 2, 3], [4, 5, 6], [7]]
const HEADLINE_ACCENT = new Set([6, 7])

function KineticHeadline({ titleId, TitleTag }) {
  return (
    <TitleTag id={titleId} className="outcome-headline">
      <span className="sr-only">{OUTCOME_INTRO.headline}</span>
      <span className="outcome-headline-visual" aria-hidden="true">
        {HEADLINE_LINES.map((line) => (
          <span key={line[0]} className="outcome-line">
            {line.map((index) => (
              <span
                key={`${OUTCOME_HEADLINE_WORDS[index]}-${index}`}
                className={`outcome-word${HEADLINE_ACCENT.has(index) ? ' is-accent' : ''}`}
                style={{ '--word-index': index }}
              >
                {OUTCOME_HEADLINE_WORDS[index]}
              </span>
            ))}
          </span>
        ))}
      </span>
    </TitleTag>
  )
}

export default function BuiltAroundOutcome() {
  const pageLevel = useContext(HeadingLevelContext)
  const TitleTag = pageLevel === 2 ? 'h3' : 'h2'
  const CardTitleTag = pageLevel === 2 ? 'h4' : 'h3'
  const pinRef = useRef(null)
  const sceneRefs = useRef([])
  const { mode, activeScene } = useOutcomeStory(pinRef, sceneRefs)
  const introId = 'section-1.3-title'
  const activeId = activeScene === 0
    ? introId
    : `${OUTCOME_CARDS[activeScene - 1]?.id ?? 'capacity'}-title`

  return (
    <section
      id="section-1.3"
      aria-labelledby={mode === 'cinematic' ? activeId : introId}
      className="outcome-root"
      data-mode={mode}
      data-motion={mode === 'reduced' ? 'reduced' : 'ready'}
      data-intro="true"
    >
      <div className="outcome-atmosphere" aria-hidden="true">
        <span className="outcome-glow outcome-glow-a" />
        <span className="outcome-glow outcome-glow-b" />
      </div>

      <div className="outcome-pin" ref={pinRef}>
        <div className="outcome-stage">
          <article
            className="outcome-scene outcome-scene-intro"
            data-scene="0"
            ref={(node) => {
              sceneRefs.current[0] = node
            }}
          >
            <header className="outcome-intro">
              <p className="outcome-kicker">{OUTCOME_INTRO.label}</p>
              <KineticHeadline titleId={introId} TitleTag={TitleTag} />
              <p className="outcome-description">{OUTCOME_INTRO.description}</p>
            </header>
          </article>

          {OUTCOME_CARDS.map((card, index) => {
            const titleId = `${card.id}-title`
            return (
              <article
                key={card.id}
                className={`outcome-scene outcome-card outcome-card-${card.id}`}
                data-scene={index + 1}
                data-card={card.id}
                data-played={mode === 'cinematic' ? 'false' : 'true'}
                data-live="false"
                aria-labelledby={titleId}
                ref={(node) => {
                  sceneRefs.current[index + 1] = node
                }}
              >
                <div className="outcome-card-stage">
                  <OutcomeVisual visual={card.visual} />
                </div>
                <div className="outcome-card-copy">
                  <CardTitleTag id={titleId} className="outcome-card-title">
                    {card.title}
                  </CardTitleTag>
                  <p className="outcome-card-description">{card.description}</p>
                </div>
              </article>
            )
          })}
        </div>
      </div>
    </section>
  )
}
