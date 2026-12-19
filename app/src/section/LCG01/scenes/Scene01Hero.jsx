import logo from '../../../assets/mindpros-logo.svg'

// One entry per motherboard module, in the order the camera visits them.
const tour = [
  { id: 'team', title: 'Build the team', description: 'Technical talent, staff augmentation, and specialized delivery teams.' },
  { id: 'system', title: 'Build the system', description: 'Discovery, experience design, engineering, testing, launch, and ongoing improvement.' },
  { id: 'infrastructure', title: 'Build the infrastructure', description: 'Data-center operations, infrastructure, connectivity, monitoring, and operational support.' },
  { id: 'mission', title: 'Built for your mission', description: 'The engagement starts with the mission, then applies the right mix of people, process, software, and infrastructure.' },
  { id: 'talent', title: 'Talent', description: 'Flexible staffing for defined roles, project teams, and specialized delivery needs.' },
  { id: 'engineering', title: 'Product engineering', description: 'Product engineering, software development, automation, and AI-enabled systems.' },
  { id: 'delivery', title: 'AI + program delivery', description: 'AI-enabled systems with controls and human review, and program management with visible risk, decisions, and outcomes.' },
  { id: 'operations', title: 'Data-center operations', description: 'Data-center planning, installation, connectivity, monitoring, and operational support.' },
]

export default function Scene01Hero() {
  return (
    <div className="lcg01-hero-stack">
      <div className="cinematic-text lcg01-hero" data-hero-summary>
        <div className="lcg01-hero-brand" data-hero-title>
          <img className="lcg01-hero-brand-logo" src={logo} alt="MindPROS" width="920" height="340" />
          <p className="cinematic-text-label">
            <span className="lcg01-hero-tagline">ENTERPRISE + PUBLIC SECTOR</span>
          </p>
        </div>
        <h1 className="cinematic-text-title" aria-label="Technology that earns its place." data-hero-heading>
          <span className="lcg01-text-line" aria-hidden="true"><span data-hero-line>Technology that <span className="lcg01-hero-accent">earns</span></span></span>
          <span className="lcg01-text-line lcg01-hero-accent" aria-hidden="true"><span data-hero-line>its place.</span></span>
        </h1>
        <p className="lcg01-hero-requirement" data-hero-requirement>Build the team, system, or infrastructure your mission requires — without adding unnecessary complexity.</p>
        <p className="lcg01-hero-capability" data-hero-capability>MindPROS brings talent, product engineering, AI, program delivery, and data-center operations together under one accountable partner.</p>
      </div>
      {/* Shown only during scroll playback; the summary already holds the full copy. */}
      <div className="cinematic-text lcg01-hero" data-hero-tour hidden>
        <img className="lcg01-hero-logo" src={logo} alt="MindPROS" width="920" height="340" />
        <div className="lcg01-hero-steps">
          {tour.map(({ id, title, description }) => (
            <div key={id} data-hero-step={id}>
              <p className="lcg01-hero-step-title">{title}</p>
              <p className="lcg01-hero-step-description">{description}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
