// P05-C03 · the sign of each credential (owner, 2026-12-27): signed contract, public
// building, identity card, people. `solid` is the shape, `lines` are cut into it.
const SHAPES = {
  doc: {
    solid: 'M5.5 1.5H13V7a1 1 0 0 0 1 1h5.5v13a1.5 1.5 0 0 1-1.5 1.5H6A1.5 1.5 0 0 1 4.5 21V2.5a1 1 0 0 1 1-1ZM14.5 1.5l5 5h-5Z',
    lines: 'M7 5.5h3.5M7 9h3.5M7 18.5c1.2 0 1.6-4.5 2.8-4.5 1 0 .7 4 1.8 4 .8 0 .9-1.5 1.7-1.5.7 0 .7 1.5 1.5 1.5H17',
  },
  hall: {
    solid: 'M12 1.5 22 6.5V9H2V6.5ZM4 10.5h2.75V18H4ZM8.4 10.5h2.75V18H8.4ZM12.85 10.5h2.75V18h-2.75ZM17.25 10.5H20V18h-2.75ZM2.5 19h19v3.5h-19Z',
    lines: 'M12 5.5v.01',
  },
  card: {
    solid: 'M2.5 3.5h19A1.5 1.5 0 0 1 23 5v14a1.5 1.5 0 0 1-1.5 1.5h-19A1.5 1.5 0 0 1 1 19V5a1.5 1.5 0 0 1 1.5-1.5Z',
    lines: 'M1 6.7h22M14.5 10.5H20M14.5 13.5H20M14.5 16.5H20M8 11.3v.01M4.8 17.3c0-3.6 6.4-3.6 6.4 0Z',
  },
  people: {
    solid: 'M4.8 5.5a2.3 2.3 0 1 1 .01 0ZM19.2 5.5a2.3 2.3 0 1 1 .01 0ZM12 8.5a2.8 2.8 0 1 1 .01 0ZM.8 14V10.5a3.5 3.5 0 0 1 6-2.45A6 6 0 0 0 5.5 14ZM23.2 14V10.5a3.5 3.5 0 0 0-6-2.45A6 6 0 0 1 18.5 14ZM7 20.5V14.5a5 5 0 0 1 10 0v6Z',
    lines: '',
  },
}

export default function Icon({ name, className }) {
  const { solid, lines } = SHAPES[name]
  return (
    <span className={className} aria-hidden="true">
      <svg viewBox="0 0 24 24" fill="none" strokeLinecap="round" strokeLinejoin="round">
        <path d={solid} fill="currentColor" />
        {lines && <path d={lines} stroke="#050a13" strokeWidth="1.3" />}
      </svg>
    </span>
  )
}
