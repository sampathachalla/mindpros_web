const headingLines = ['Accountable', 'technology delivery,', 'across the work.']

export default function Scene02Introduction() {
  return (
    <div className="cinematic-text lcg01-introduction">
      <p className="cinematic-text-label" data-intro-title>ABOUT MINDPROS</p>
      <h2 className="cinematic-text-title" aria-label={headingLines.join(' ')} data-intro-heading>
        {headingLines.map((line) => (
          <span key={line} className="lcg01-text-line" aria-hidden="true">
            <span data-intro-line>{line}</span>
          </span>
        ))}
      </h2>
      <p data-intro-description>Founded in January 2013, MindPROS brings together technical talent, product engineering, AI-enabled systems, project leadership, infrastructure operations, and public-sector contract delivery for organizations that need clarity from requirement through operation.</p>
    </div>
  )
}
