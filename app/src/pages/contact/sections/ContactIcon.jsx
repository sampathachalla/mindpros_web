const PATHS = {
  phone: (
    <path d="M6.6 3.5 L9.2 3.2 L10.6 7.4 L8.7 8.8 C9.6 11 11.3 12.6 13.4 13.6 L14.9 11.7 L19 13.2 L18.7 15.9 C18.6 17 17.6 17.8 16.5 17.7 C10.4 17.2 5.6 12.3 5 6.2 C4.9 5 5.5 3.7 6.6 3.5 Z" />
  ),
  email: (
    <>
      <rect x="3.5" y="5.5" width="17" height="13" rx="2" />
      <path d="M4 7 L12 13 L20 7" />
    </>
  ),
  government: (
    <>
      <path d="M3.5 9 L12 4.5 L20.5 9 Z" />
      <path d="M6 11 V17 M10 11 V17 M14 11 V17 M18 11 V17 M3.5 19.5 H20.5" />
    </>
  ),
  talent: (
    <>
      <circle cx="9" cy="8.5" r="3" />
      <path d="M3.5 18.5 C3.5 14.8 14.5 14.8 14.5 18.5" />
      <circle cx="16.5" cy="9.5" r="2.3" />
      <path d="M15.5 14 C18.5 13.8 20.5 15.2 20.5 18" />
    </>
  ),
  external: <path d="M14 4.5 H19.5 V10 M19.5 4.5 L11 13 M17 14 V19.5 H4.5 V7 H10" />,
  edit: (
    <>
      <path d="M14.5 5 L19 9.5 L9 19.5 H4.5 V15 Z" />
      <path d="M12.5 7 L17 11.5" />
    </>
  ),
  note: (
    <>
      <rect x="5" y="3.5" width="14" height="17" rx="2" />
      <path d="M8.5 8.5 H15.5 M8.5 12 H15.5 M8.5 15.5 H12.5" />
    </>
  ),
}

export default function ContactIcon({ name, className = 'cr-glyph' }) {
  return (
    <svg className={className} viewBox="0 0 24 24" aria-hidden="true" focusable="false">
      <g fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round">
        {PATHS[name]}
      </g>
    </svg>
  )
}
