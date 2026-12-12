import { useContext, useRef } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'
import { ENGAGE_STAGES, HOW_WE_ENGAGE, STAGE_COUNT } from '../capabilitiesContent'
import EngageVisual from './EngageVisual'
import useEngageStory from './useEngageStory'

export default function HowWeEngage({ mode }) {
  const pageLevel = useContext(HeadingLevelContext)
  const Heading = pageLevel === 2 ? 'h3' : 'h2'
  const StageHeading = pageLevel === 2 ? 'h4' : 'h3'
  const pinRef = useRef(null)
  const tabRefs = useRef([])
  const { activeStage, goToStage } = useEngageStory({ pinRef, mode })
  const keepAllStagesAccessible = mode === 'reduced'

  const focusStage = (index) => {
    const next = ((index % STAGE_COUNT) + STAGE_COUNT) % STAGE_COUNT
    goToStage(next)
    tabRefs.current[next]?.focus()
  }

  const onTabKeyDown = (event) => {
    if (event.key === 'ArrowRight' || event.key === 'ArrowDown') {
      event.preventDefault()
      focusStage(activeStage + 1)
      return
    }
    if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') {
      event.preventDefault()
      focusStage(activeStage - 1)
      return
    }
    if (event.key === 'Home') {
      event.preventDefault()
      focusStage(0)
      return
    }
    if (event.key === 'End') {
      event.preventDefault()
      focusStage(STAGE_COUNT - 1)
    }
  }

  return (
    <section
      id="section-2.3"
      aria-labelledby="section-2.3-title"
      className="cap-engage"
    >
      <div ref={pinRef} className="cap-engage-pin">
        <span className="cap-keylight cap-keylight-engage" aria-hidden="true" />
        <div className="cap-engage-layout">
          <div className="cap-engage-copy">
            <p className="cap-kicker">{HOW_WE_ENGAGE.label}</p>
            <Heading id="section-2.3-title" className="cap-section-heading">
              {HOW_WE_ENGAGE.heading}
            </Heading>
            <p className="cap-section-body">{HOW_WE_ENGAGE.description}</p>
            <div
              className="cap-progress"
              role="tablist"
              aria-label="Engagement stages"
              onKeyDown={onTabKeyDown}
            >
              {ENGAGE_STAGES.map((stage, index) => (
                <button
                  key={stage.id}
                  ref={(node) => {
                    tabRefs.current[index] = node
                  }}
                  type="button"
                  role="tab"
                  id={`${stage.id}-tab`}
                  className={`cap-progress-btn cap-focus${index === activeStage ? ' is-active' : ''}`}
                  aria-selected={index === activeStage}
                  aria-controls={`${stage.id}-panel`}
                  aria-label={`${stage.number} ${stage.title}`}
                  tabIndex={index === activeStage ? 0 : -1}
                  onClick={() => goToStage(index)}
                />
              ))}
            </div>
          </div>
          <div className="cap-engage-stage">
            <EngageVisual stage={activeStage} />
            <div className="cap-stage-cycle">
              {ENGAGE_STAGES.map((stage, index) => {
                const active = index === activeStage
                return (
                  <article
                    key={stage.id}
                    id={`${stage.id}-panel`}
                    role="tabpanel"
                    aria-labelledby={`${stage.id}-tab`}
                    aria-hidden={active || keepAllStagesAccessible ? undefined : true}
                    data-stage={index}
                    className={`cap-stage-card${active ? ' is-active' : ''}`}
                  >
                    <p className="cap-stage-number">{stage.number}</p>
                    <StageHeading id={`${stage.id}-title`} className="cap-stage-title">
                      {stage.title}
                    </StageHeading>
                    <p className="cap-stage-body">{stage.description}</p>
                  </article>
                )
              })}
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
