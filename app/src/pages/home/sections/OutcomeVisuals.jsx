const PEOPLE = [
  { initials: 'AE', role: 'Cloud', x: '6%', y: '14%', dx: '-28%', dy: '-22%', delay: '0ms' },
  { initials: 'MK', role: 'Data', x: '38%', y: '4%', dx: '4%', dy: '-30%', delay: '90ms' },
  { initials: 'RS', role: 'Security', x: '68%', y: '16%', dx: '30%', dy: '-18%', delay: '180ms' },
  { initials: 'JL', role: 'Delivery', x: '12%', y: '58%', dx: '-24%', dy: '26%', delay: '270ms' },
  { initials: 'PN', role: 'Platform', x: '64%', y: '58%', dx: '26%', dy: '28%', delay: '360ms' },
]

const LANES = [
  { name: 'Scope', shift: '-18%', width: '72%', delay: '0ms' },
  { name: 'Build', shift: '22%', width: '84%', delay: '120ms' },
  { name: 'Risk', shift: '-12%', width: '58%', delay: '240ms' },
  { name: 'Decision', shift: '16%', width: '66%', delay: '360ms' },
]

const CHECKS = ['Capture', 'Staff', 'Comply', 'Report']

function CapacityVisual() {
  return (
    <div className="ov ov-capacity" aria-hidden="true">
      <svg className="ov-links" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
        <path className="ov-link" pathLength="1" d="M18 28 C 34 28, 42 46, 50 50" style={{ '--delay': '280ms' }} />
        <path className="ov-link" pathLength="1" d="M50 16 C 50 28, 50 40, 50 50" style={{ '--delay': '340ms' }} />
        <path className="ov-link" pathLength="1" d="M82 30 C 68 32, 58 42, 50 50" style={{ '--delay': '400ms' }} />
        <path className="ov-link" pathLength="1" d="M22 72 C 34 66, 42 58, 50 50" style={{ '--delay': '460ms' }} />
        <path className="ov-link" pathLength="1" d="M78 74 C 66 66, 58 58, 50 50" style={{ '--delay': '520ms' }} />
      </svg>
      <div className="ov-plate" aria-hidden="true">
        <span>Team</span>
      </div>
      {PEOPLE.map((person) => (
        <article
          key={person.initials}
          className="ov-person"
          style={{
            left: person.x,
            top: person.y,
            '--dx': person.dx,
            '--dy': person.dy,
            '--delay': person.delay,
          }}
        >
          <span className="ov-avatar">{person.initials}</span>
          <span className="ov-person-copy">
            <span className="ov-role">{person.role}</span>
            <span className="ov-skill" />
          </span>
        </article>
      ))}
    </div>
  )
}

function DeliveryVisual() {
  return (
    <div className="ov ov-delivery" aria-hidden="true">
      <div className="ov-scene">
        <div className="ov-wire" aria-hidden="true">
          <span />
          <span />
          <span />
        </div>
        <div className="ov-app">
          <header className="ov-app-bar">
            <span>Release</span>
            <span className="ov-app-status">In build</span>
          </header>
          <div className="ov-app-body">
            <ol className="ov-steps">
              <li>Discover</li>
              <li>Design</li>
              <li>Build</li>
              <li>Launch</li>
            </ol>
            <div className="ov-canvas">
              <svg viewBox="0 0 160 54" aria-hidden="true">
                <path className="ov-chart" pathLength="1" d="M4 42 C 28 42, 36 18, 58 22 S 96 8, 156 14" />
              </svg>
              <div className="ov-modules">
                <span>Scope</span>
                <span>Build</span>
                <span>Test</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

function AutomationVisual() {
  return (
    <div className="ov ov-automation" aria-hidden="true">
      <ul className="ov-sources">
        {['Brief', 'Record', 'Rule'].map((label, index) => (
          <li key={label} style={{ '--delay': `${index * 120}ms` }}>{label}</li>
        ))}
      </ul>
      <svg className="ov-flow" viewBox="0 0 240 120" preserveAspectRatio="none" aria-hidden="true">
        <path className="ov-link" pathLength="1" d="M4 22 C 48 22, 62 60, 92 60" />
        <path className="ov-link" pathLength="1" d="M4 60 H 92" />
        <path className="ov-link" pathLength="1" d="M4 98 C 48 98, 62 60, 92 60" />
        <path className="ov-link ov-link-out" pathLength="1" d="M148 60 H 232" />
      </svg>
      <div className="ov-core" aria-hidden="true">
        <span className="ov-ring" />
        <span className="ov-core-label">Process</span>
      </div>
      <div className="ov-review">Review</div>
      <div className="ov-result">
        <span>Result</span>
        <span />
        <span />
      </div>
    </div>
  )
}

function ControlVisual() {
  return (
    <div className="ov ov-control" aria-hidden="true">
      <ol className="ov-lanes">
        {LANES.map((lane) => (
          <li key={lane.name} style={{ '--delay': lane.delay }}>
            <span className="ov-lane-name">{lane.name}</span>
            <span className="ov-lane-track">
              <span
                className="ov-lane-bar"
                style={{ '--shift': lane.shift, '--bar': lane.width }}
              />
            </span>
            <span className="ov-mile" />
          </li>
        ))}
      </ol>
      <span className="ov-now" aria-hidden="true" />
    </div>
  )
}

function ResilienceVisual() {
  return (
    <div className="ov ov-resilience" aria-hidden="true">
      <div className="ov-room">
        <div className="ov-rack">
          {[0, 1, 2, 3].map((unit) => (
            <span key={unit} className="ov-unit" style={{ '--delay': `${unit * 110}ms` }}>
              <i />
            </span>
          ))}
        </div>
        <div className="ov-rack ov-rack-far">
          {[0, 1, 2].map((unit) => (
            <span key={unit} className="ov-unit" style={{ '--delay': `${160 + unit * 110}ms` }}>
              <i />
            </span>
          ))}
        </div>
      </div>
      <div className="ov-monitor">
        <span>Primary link</span>
        <span>Redundant link</span>
        <svg viewBox="0 0 120 36" aria-hidden="true">
          <path className="ov-link" pathLength="1" d="M4 10 H 116" />
          <path className="ov-link" pathLength="1" d="M4 26 C 40 26, 70 10, 116 10" style={{ '--delay': '180ms' }} />
        </svg>
      </div>
    </div>
  )
}

function PublicSectorVisual() {
  return (
    <div className="ov ov-public" aria-hidden="true">
      {['Contract', 'Milestones', 'Oversight'].map((title, index) => (
        <article key={title} className={`ov-sheet ov-sheet-${index + 1}`} style={{ '--delay': `${index * 140}ms` }}>
          <p>{title}</p>
          <span />
          <span />
          <span />
        </article>
      ))}
      <ol className="ov-checks">
        {CHECKS.map((label, index) => (
          <li key={label} style={{ '--delay': `${420 + index * 140}ms` }}>{label}</li>
        ))}
      </ol>
    </div>
  )
}

const VISUALS = {
  capacity: CapacityVisual,
  delivery: DeliveryVisual,
  automation: AutomationVisual,
  control: ControlVisual,
  resilience: ResilienceVisual,
  'public-sector': PublicSectorVisual,
}

export default function OutcomeVisual({ visual }) {
  const Scene = VISUALS[visual]
  return Scene ? <Scene /> : null
}
