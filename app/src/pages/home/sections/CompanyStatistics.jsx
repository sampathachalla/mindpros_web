import { useContext, useEffect, useRef, useState } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'
import { HOME_STATS } from './homeContent'
import useHomeReveal from './useHomeReveal'
import './home-sections.css'

function useCountUp(target, { revealed, reducedMotion, pageVisible }) {
  const [value, setValue] = useState(reducedMotion ? target : 0)
  const frameRef = useRef(0)
  const finishedRef = useRef(reducedMotion)

  useEffect(() => {
    if (reducedMotion || finishedRef.current) {
      setValue(target)
      finishedRef.current = true
      return undefined
    }

    if (!revealed) {
      setValue(0)
      return undefined
    }

    if (!pageVisible) {
      setValue(target)
      finishedRef.current = true
      return undefined
    }

    const start = performance.now()
    const duration = 900

    const tick = (now) => {
      const progress = Math.min(1, (now - start) / duration)
      const eased = 1 - (1 - progress) ** 3
      setValue(Math.round(target * eased))
      if (progress < 1) {
        frameRef.current = window.requestAnimationFrame(tick)
        return
      }
      finishedRef.current = true
    }

    frameRef.current = window.requestAnimationFrame(tick)

    return () => {
      window.cancelAnimationFrame(frameRef.current)
    }
  }, [target, revealed, reducedMotion, pageVisible])

  return value
}

function StatValue({ value, suffix, revealed, reducedMotion, pageVisible }) {
  const display = useCountUp(value, { revealed, reducedMotion, pageVisible })
  const finalText = `${value}${suffix}`

  return (
    <p className="home-stats-value">
      <span aria-hidden="true">
        {display}
        {suffix}
      </span>
      <span className="sr-only">{finalText}</span>
    </p>
  )
}

export default function CompanyStatistics() {
  const pageLevel = useContext(HeadingLevelContext)
  const Title = pageLevel === 2 ? 'h3' : 'h2'
  const sectionRef = useRef(null)
  const { revealed, reducedMotion, pageVisible } = useHomeReveal(sectionRef)

  return (
    <section
      ref={sectionRef}
      id="section-1.6"
      aria-labelledby="section-1.6-title"
      className="home-stats-band"
      data-motion={reducedMotion ? 'reduced' : 'ready'}
      data-revealed={revealed ? 'true' : 'false'}
    >
      <Title id="section-1.6-title" className="sr-only">
        Company statistics
      </Title>
      <span className="home-stats-glow" aria-hidden="true" />
      <dl className="home-stats">
        {HOME_STATS.map((stat, index) => (
          <div key={stat.label} className="home-stats-item" style={{ '--stagger': index }}>
            <dt className="home-stats-label">{stat.label}</dt>
            <dd>
              <StatValue
                value={stat.value}
                suffix={stat.suffix}
                revealed={revealed}
                reducedMotion={reducedMotion}
                pageVisible={pageVisible}
              />
            </dd>
          </div>
        ))}
      </dl>
    </section>
  )
}
