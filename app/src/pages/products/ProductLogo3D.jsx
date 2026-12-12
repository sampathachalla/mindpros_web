const NAVY = '#2b2e8c'
const CYAN = '#12a6e0'
const BLUE = '#1f8ad6'
const FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
const DEPTH_LAYERS = 7

function PartnerMark() {
  return (
    <svg viewBox="0 0 320 140" className="plog-svg" aria-hidden="true" focusable="false">
      <text x="160" y="62" textAnchor="middle" fill={NAVY} fontFamily={FONT} fontWeight="600" fontSize="54">
        Partner
      </text>
      <text x="22" y="118" fill={CYAN} fontFamily={FONT} fontWeight="700" fontSize="46" textLength="136" lengthAdjust="spacingAndGlyphs">
        DASHB
      </text>
      <g transform="translate(160 80)">
        <path d="M17 0 L34 6 V20 C34 30 27 37 17 41 C7 37 0 30 0 20 V6 Z" fill="none" stroke={CYAN} strokeWidth="5" />
        <path d="M10 21 L15 26 L25 15" fill="none" stroke={NAVY} strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round" />
      </g>
      <text x="198" y="118" fill={CYAN} fontFamily={FONT} fontWeight="700" fontSize="46" textLength="100" lengthAdjust="spacingAndGlyphs">
        ARD
      </text>
    </svg>
  )
}

function VisitorMark() {
  return (
    <svg viewBox="0 0 320 140" className="plog-svg" aria-hidden="true" focusable="false">
      <text x="160" y="88" textAnchor="middle" fontFamily={FONT} fontWeight="700" fontSize="52" textLength="288" lengthAdjust="spacingAndGlyphs">
        <tspan fill={NAVY}>Visitor</tspan>
        <tspan fill={BLUE}>PROS</tspan>
      </text>
    </svg>
  )
}

function HealthMark() {
  return (
    <svg viewBox="0 0 320 140" className="plog-svg" aria-hidden="true" focusable="false">
      <text x="14" y="88" fill={NAVY} fontFamily={FONT} fontWeight="600" fontSize="50">e</text>
      <g transform="translate(46 50)" fill="none" stroke={NAVY} strokeWidth="6" strokeLinecap="round">
        <path d="M4 0 V40" />
        <path d="M26 0 V40" />
        <path d="M4 20 H26" />
        <path d="M26 6 C34 6 36 14 30 18" stroke={CYAN} strokeWidth="3" />
        <circle cx="30" cy="20" r="3" stroke={CYAN} strokeWidth="3" />
      </g>
      <text x="84" y="88" fontFamily={FONT} fontWeight="600" fontSize="50" textLength="222" lengthAdjust="spacingAndGlyphs">
        <tspan fill={NAVY}>ealth</tspan>
        <tspan fill={CYAN} fontWeight="700">PROS</tspan>
      </text>
    </svg>
  )
}

function DataMark() {
  return (
    <svg viewBox="0 0 320 140" className="plog-svg" aria-hidden="true" focusable="false">
      <text x="12" y="88" fill={NAVY} fontFamily={FONT} fontWeight="600" fontSize="54">e</text>
      <rect x="46" y="56" width="8" height="8" fill={CYAN} />
      <rect x="46" y="72" width="8" height="8" fill={CYAN} />
      <text x="60" y="88" fontFamily={FONT} fontWeight="600" fontSize="54" textLength="250" lengthAdjust="spacingAndGlyphs">
        <tspan fill={NAVY}>Data</tspan>
        <tspan fill={CYAN} fontWeight="700">PROS</tspan>
      </text>
    </svg>
  )
}

function SchoolMark() {
  return (
    <svg viewBox="0 0 320 140" className="plog-svg" aria-hidden="true" focusable="false">
      <text x="10" y="88" fill={NAVY} fontFamily={FONT} fontWeight="600" fontSize="48" textLength="104" lengthAdjust="spacingAndGlyphs">
        eSch
      </text>
      <g transform="translate(118 58)">
        <circle cx="13" cy="19" r="11" fill="none" stroke={NAVY} strokeWidth="5" />
        <path d="M0 6 L13 0 L26 6 L13 12 Z" fill={CYAN} />
      </g>
      <text x="148" y="88" fontFamily={FONT} fontWeight="600" fontSize="48" textLength="162" lengthAdjust="spacingAndGlyphs">
        <tspan fill={NAVY}>ol</tspan>
        <tspan fill={CYAN} fontWeight="700">PROS</tspan>
      </text>
    </svg>
  )
}

const MARKS = {
  partner: PartnerMark,
  visitor: VisitorMark,
  health: HealthMark,
  data: DataMark,
  school: SchoolMark,
}

export default function ProductLogo3D({ logo, name, size = 'md', className = '', style }) {
  const Mark = MARKS[logo]
  if (!Mark) return null

  return (
    <div
      className={`plog plog-${size} ${className}`.trim()}
      style={style}
      role="img"
      aria-label={`${name} logo`}
    >
      <div className="plog-plate">
        {Array.from({ length: DEPTH_LAYERS }, (_, index) => (
          <span key={index} className="plog-depth" style={{ '--layer': index + 1 }} aria-hidden="true" />
        ))}
        <div className="plog-face">
          <Mark />
          <span className="plog-sheen" aria-hidden="true" />
        </div>
      </div>
      <span className="plog-shadow" aria-hidden="true" />
    </div>
  )
}
