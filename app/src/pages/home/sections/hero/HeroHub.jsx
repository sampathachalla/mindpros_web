import { useCallback, useRef } from 'react'
import { getHubLayout } from './heroScenes'
import Glyph from './heroGlyphs'

const focusRing =
  'focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-sky-300'

function HubIcon({ kind, active }) {
  return (
    <span className={`hero-iso ${active ? 'is-active' : ''}`} aria-hidden="true">
      <span className="hero-iso-shadow" />
      <span className={`hero-glyph hero-glyph-${kind}`}>
        <Glyph kind={kind} />
      </span>
    </span>
  )
}

export default function HeroHub({
  sceneIndex,
  mode,
  onSelectPillar,
  entered,
  settled,
}) {
  const stageRef = useRef(null)
  const pillars = getHubLayout(sceneIndex)
  const allowMotion = mode === 'cinematic'
  const connected = sceneIndex === 5
  const intro = sceneIndex === 0

  const onPointerMove = useCallback((event) => {
    if (!allowMotion || !stageRef.current) return
    const rect = event.currentTarget.getBoundingClientRect()
    const x = (event.clientX - rect.left) / rect.width - 0.5
    const y = (event.clientY - rect.top) / rect.height - 0.5
    stageRef.current.style.setProperty('--px', x.toFixed(3))
    stageRef.current.style.setProperty('--py', y.toFixed(3))
  }, [allowMotion])

  const onPointerLeave = useCallback(() => {
    if (!stageRef.current) return
    stageRef.current.style.setProperty('--px', '0')
    stageRef.current.style.setProperty('--py', '0')
  }, [])

  return (
    <div
      className={`hero-hub ${entered ? 'is-entered' : ''} ${settled ? 'is-settled' : ''} ${mode !== 'cinematic' ? 'is-compact' : ''} ${connected ? 'is-connected' : ''} ${intro ? 'is-intro' : ''}`}
      data-scene={sceneIndex}
      onPointerMove={onPointerMove}
      onPointerLeave={onPointerLeave}
    >
      <div ref={stageRef} className="hero-stage">
        <div className="hero-grain" aria-hidden="true" />
        <div className="hero-light" aria-hidden="true" />
        <div className="hero-ecosystem">
          <svg
            className="hero-paths"
            viewBox="0 0 100 100"
            preserveAspectRatio="none"
            aria-hidden="true"
            focusable="false"
          >
            {pillars.map((pillar) => (
              <g key={pillar.id} className={`hero-spoke ${pillar.lit ? 'is-lit' : ''} ${pillar.dimmed ? 'is-dimmed' : ''}`}>
                <path className="hero-path-glow" d={pillar.path} pathLength="1" />
                <path className="hero-path" d={pillar.path} pathLength="1" />
              </g>
            ))}
          </svg>

          <div className="hero-core">
            <HubIcon kind="core" active={intro || connected} />
            <span className="hero-core-label">MindPROS</span>
          </div>

          <p className="sr-only">
            MindPROS sits at the center of Talent, Build, Operate, and Govern.
          </p>

          <div className="hero-pillars" role="group" aria-label="MindPROS delivery pillars">
            {pillars.map((pillar, index) => (
              <button
                key={pillar.id}
                type="button"
                className={`hero-pillar ${pillar.focused ? 'is-focused' : ''} ${pillar.dimmed ? 'is-dimmed' : ''} ${pillar.lit ? 'is-lit' : ''} ${focusRing}`}
                style={{
                  left: `${pillar.x}%`,
                  top: `${pillar.y}%`,
                  '--pillar-delay': `${index * 0.12}s`,
                }}
                aria-pressed={pillar.focused}
                aria-label={`${pillar.name}, ${pillar.domain}`}
                onClick={() => onSelectPillar(pillar.scene)}
              >
                <HubIcon kind={pillar.id} active={pillar.lit && !pillar.dimmed} />
                <span className="hero-pillar-name">{pillar.name}</span>
                <span className="hero-pillar-domain">{pillar.domain}</span>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
