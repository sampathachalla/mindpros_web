export default function Scene01Hero() {
  return (
    <div className="cinematic-text lcg01-hero">
      <p className="cinematic-text-label" data-hero-title>
        <span>MINDPROS INC. —</span>{' '}<span>ENTERPRISE + PUBLIC SECTOR</span>
      </p>
      <h1 className="cinematic-text-title" aria-label="Technology that earns its place." data-hero-heading>
        <span className="lcg01-text-line" aria-hidden="true"><span data-hero-line>Technology that</span></span>
        <span className="lcg01-text-line lcg01-hero-accent" aria-hidden="true"><span data-hero-line>earns its place.</span></span>
      </h1>
      <p className="lcg01-hero-requirement" data-hero-requirement>Build the team, system, or infrastructure your mission requires — without adding unnecessary complexity.</p>
      <p className="lcg01-hero-capability" data-hero-capability>MindPROS brings talent, product engineering, AI, program delivery, and data-center operations together under one accountable partner.</p>
    </div>
  )
}
