// The small line icon in a button, instead of an arrow typed as text.
const LINES = {
  right: 'M3 8h10M9 4l4 4-4 4',
  left: 'M13 8H3M7 4 3 8l4 4',
  down: 'M8 3v10M4 9l4 4 4-4',
  upright: 'M4.5 11.5l7-7M5.5 4.5h6v6',
  close: 'M4 4l8 8M12 4l-8 8',
}

export default function Arrow({ to = 'right' }) {
  return (
    <svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" style={{ flex: 'none' }} aria-hidden="true" focusable="false">
      <path d={LINES[to]} />
    </svg>
  )
}
