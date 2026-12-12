const PATHS = {
  code: ['M8 8 3 12l5 4', 'M16 8l5 4-5 4', 'M14 5l-4 14'],
  cloud: ['M7 18h10a4 4 0 0 0 .6-7.95A6 6 0 0 0 6.2 9.1 4.5 4.5 0 0 0 7 18Z'],
  chart: ['M4 4v16h16', 'M7 15l4-4 3 3 5-6'],
  checklist: ['M4 6l1.5 1.5L8 5', 'M11 6.5h9', 'M4 12l1.5 1.5L8 11', 'M11 12.5h9', 'M4 18h4', 'M11 18.5h9'],
  shield: ['M12 3 5 6v5.5c0 4.3 2.9 8 7 9.5 4.1-1.5 7-5.2 7-9.5V6l-7-3Z', 'M9 12l2 2 4-4'],
}

export function ExpertiseIcon({ name }) {
  return (
    <svg
      className="careers-icon"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.6"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      {PATHS[name].map((d) => (
        <path key={d} d={d} pathLength="1" />
      ))}
    </svg>
  )
}

export function ExternalIcon() {
  return (
    <svg
      className="careers-external"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      <path d="M14 4h6v6" />
      <path d="M20 4l-9 9" />
      <path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5" />
    </svg>
  )
}
