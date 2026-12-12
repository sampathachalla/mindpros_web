const PATHS = {
  partner: (
    <>
      <path d="M4 18 L9 12 L13 15 L20 7" />
      <path d="M15 7 H20 V12" />
    </>
  ),
  visitor: (
    <>
      <rect x="3" y="5" width="18" height="14" rx="2" />
      <circle cx="9" cy="11" r="2.2" />
      <path d="M5.5 16 C6.5 14 11.5 14 12.5 16" />
      <path d="M15 10 H19 M15 13 H18" />
    </>
  ),
  health: (
    <>
      <path d="M12 20 L4.5 12.5 A4.2 4.2 0 0 1 12 6.8 A4.2 4.2 0 0 1 19.5 12.5 Z" />
      <path d="M8 12 H10.5 L11.5 10 L13 14 L14 12 H16" />
    </>
  ),
  data: (
    <>
      <ellipse cx="12" cy="6" rx="7" ry="2.6" />
      <path d="M5 6 V12 C5 13.5 8 14.6 12 14.6 C16 14.6 19 13.5 19 12 V6" />
      <path d="M5 12 V18 C5 19.5 8 20.6 12 20.6 C16 20.6 19 19.5 19 18 V12" />
    </>
  ),
  school: (
    <>
      <path d="M2 9.5 L12 5 L22 9.5 L12 14 Z" />
      <path d="M6 11.5 V16 C8 18 16 18 18 16 V11.5" />
      <path d="M22 9.5 V14" />
    </>
  ),
}

export default function ProductIcon({ logo }) {
  return (
    <svg className="pk-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
      <g fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
        {PATHS[logo]}
      </g>
    </svg>
  )
}
