import { Component, Suspense, lazy, useRef, useState } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useGSAP } from '@gsap/react'
import { useHeadingTags } from '../../products/sections/shared'
import { usePageVisible, useReveal } from '../../products/useProductsMotion'
import { OFFICES, OFFICES_HEADING } from '../contactContent'
import { LAND, equirect } from '../globeData'

gsap.registerPlugin(ScrollTrigger, useGSAP)

const GlobeScene = lazy(() => import('./GlobeScene'))
const HQ_ID = OFFICES.find((office) => office.hq)?.id ?? OFFICES[0].id
const MAP = { width: 360, height: 180, crop: { x: 70, y: 22, width: 120, height: 60 } }

function supportsWebGL() {
  try {
    const canvas = document.createElement('canvas')
    return Boolean(canvas.getContext('webgl2') || canvas.getContext('webgl'))
  } catch {
    return false
  }
}

class SceneBoundary extends Component {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  render() {
    return this.state.failed ? this.props.fallback : this.props.children
  }
}

function StaticMap({ activeId }) {
  const { crop } = MAP
  return (
    <svg
      className="og-static"
      viewBox={`${crop.x} ${crop.y} ${crop.width} ${crop.height}`}
      preserveAspectRatio="xMidYMid slice"
      aria-hidden="true"
      focusable="false"
    >
      {LAND.map((ring) => (
        <polygon
          key={ring[0].join(',')}
          className="og-static-land"
          points={ring.map(([lon, lat]) => equirect(lat, lon, MAP.width, MAP.height).join(',')).join(' ')}
        />
      ))}
      {OFFICES.map((office) => {
        const [x, y] = equirect(office.lat, office.lon, MAP.width, MAP.height)
        const active = office.id === activeId
        return (
          <g key={office.id} className={`og-static-pin${active ? ' is-active' : ''}`}>
            <circle cx={x} cy={y} r={active ? 1.4 : 0.9} />
            <text x={x + 1.8} y={y + 0.6}>
              {office.name}
            </text>
          </g>
        )
      })}
    </svg>
  )
}

export default function OfficeGlobe() {
  const { SectionTag } = useHeadingTags()
  const rootRef = useRef(null)
  const stageRef = useRef(null)
  const progressRef = useRef(0)
  const invalidateRef = useRef(null)
  const [activeId, setActiveId] = useState(HQ_ID)
  const [webgl] = useState(supportsWebGL)
  const { revealed, inView, reducedMotion } = useReveal(rootRef, { threshold: 0.05, once: false })
  const pageVisible = usePageVisible()
  const showGlobe = webgl && !reducedMotion
  const live = inView && pageVisible

  useGSAP(
    () => {
      if (!showGlobe) return
      ScrollTrigger.create({
        trigger: stageRef.current,
        start: 'top bottom',
        end: 'center center',
        scrub: true,
        onUpdate: (self) => {
          progressRef.current = self.progress
          invalidateRef.current?.()
        },
      })
    },
    { scope: rootRef, dependencies: [showGlobe], revertOnUpdate: true },
  )

  const fallback = <StaticMap activeId={activeId} />

  return (
    <section
      ref={rootRef}
      className="og-root"
      aria-labelledby="contact-offices-title"
      data-revealed={revealed ? 'true' : 'false'}
      data-motion={reducedMotion ? 'reduced' : 'ready'}
    >
      <SectionTag id="contact-offices-title" className="sr-only">
        {OFFICES_HEADING}
      </SectionTag>

      <div ref={stageRef} className="og-stage">
        <span className="og-halo" aria-hidden="true" />
        {showGlobe ? (
          <SceneBoundary fallback={fallback}>
            <Suspense fallback={fallback}>
              <GlobeScene
                activeId={activeId}
                live={live}
                progressRef={progressRef}
                invalidateRef={invalidateRef}
              />
            </Suspense>
          </SceneBoundary>
        ) : (
          fallback
        )}
      </div>

      <ul className="og-list">
        {OFFICES.map((office, index) => (
          <li key={office.id} style={{ '--stagger': index }}>
            <button
              type="button"
              className="og-office"
              aria-pressed={office.id === activeId}
              onClick={() => setActiveId(office.id)}
              onFocus={() => setActiveId(office.id)}
              onPointerEnter={() => setActiveId(office.id)}
            >
              <span className="og-office-dot" aria-hidden="true" />
              <span className="og-office-name">{office.name}</span>
              <span className="og-office-detail">{office.detail}</span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  )
}
