export default function CinematicText({ label, title, heading: Heading = 'h2', children }) {
  return (
    <div className="cinematic-text">
      {label && <p className="cinematic-text-label">{label}</p>}
      <Heading className="cinematic-text-title">{title}</Heading>
      {children}
    </div>
  )
}
