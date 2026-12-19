const principles = [
  {
    id: 'clarity',
    label: '01 / CLARITY',
    lines: ['Define the result'],
    description: 'Translate the request into a shared outcome, an accountable owner, and visible measures of progress.',
  },
  {
    id: 'fit',
    label: '02 / FIT',
    lines: ['Use the right', 'delivery model'],
    description: 'Apply an individual specialist, an integrated team, or a managed program according to the need.',
  },
  {
    id: 'continuity',
    label: '03 / CONTINUITY',
    lines: ['Stay through', 'operation'],
    description: 'Carry context from planning into implementation, knowledge transfer, support, and improvement.',
  },
]

function PhilosophyHeading({ as: Heading, lines }) {
  return (
    <Heading className="cinematic-text-title" aria-label={lines.join(' ')} data-philosophy-heading>
      {lines.map((line) => (
        <span key={line} className="lcg01-text-line" aria-hidden="true"><span data-philosophy-line>{line}</span></span>
      ))}
    </Heading>
  )
}

export default function Scene03Philosophy() {
  return (
    <div className="lcg01-philosophy">
      <div className="cinematic-text" data-philosophy-beat="overview">
        <p className="cinematic-text-label" data-philosophy-title>THE OPERATING IDEA</p>
        <PhilosophyHeading as="h2" lines={['Connect the', 'people, system,', 'and program.']} />
        <p data-philosophy-description>Technology work often crosses organizational boundaries. MindPROS is structured to reduce the gaps between staffing, solution design, implementation, governance, and ongoing support.</p>
      </div>
      {principles.map(({ id, label, lines, description }) => (
        <article key={id} className="cinematic-text" data-philosophy-beat={id}>
          <p className="cinematic-text-label" data-philosophy-title>{label}</p>
          <PhilosophyHeading as="h3" lines={lines} />
          <p data-philosophy-description>{description}</p>
        </article>
      ))}
    </div>
  )
}
