// LCG05 · shared art helpers. Every product illustration lives in one 1600×900
// coordinate space on midnight #071329, so the morphs between products are real
// shape changes. This file and the product files use no imports except this one:
// the HyperFrames build script inlines them as plain scripts.
export const ART_W = 1600
export const ART_H = 900
export const MIDNIGHT = '#071329'
// Every product draws in the same space, scaled up around the centre so the
// illustration fills the central 70 percent of the stage.
export const ART_T = 'translate(800 450) scale(1.3) translate(-800 -450)'

// Seeded random numbers (mulberry32). Never Math.random: every frame must be
// the same on every play, render and scrub.
export function seeded(seed) {
  let a = seed >>> 0
  return function next() {
    a = (a + 0x6d2b79f5) >>> 0
    let t = a
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

// Smooth path through points (Catmull-Rom converted to cubic Béziers).
export function smoothPath(points) {
  let d = `M${points[0][0]} ${points[0][1]}`
  for (let i = 0; i < points.length - 1; i += 1) {
    const p0 = points[i - 1] ?? points[i]
    const p1 = points[i]
    const p2 = points[i + 1]
    const p3 = points[i + 2] ?? p2
    const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6]
    const c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6]
    d += ` C${c1[0].toFixed(1)} ${c1[1].toFixed(1)} ${c2[0].toFixed(1)} ${c2[1].toFixed(1)} ${p2[0]} ${p2[1]}`
  }
  return d
}

// Rounded rectangle as path data (MorphSVG morphs paths, not <rect>).
export function roundRect(x, y, w, h, r) {
  const k = Math.min(r, w / 2, h / 2)
  return `M${x + k} ${y}H${x + w - k}Q${x + w} ${y} ${x + w} ${y + k}V${y + h - k}Q${x + w} ${y + h} ${x + w - k} ${y + h}`
    + `H${x + k}Q${x} ${y + h} ${x} ${y + h - k}V${y + k}Q${x} ${y} ${x + k} ${y}Z`
}

// A person symbol (head and shoulders) centred on (cx, cy), as markup.
export function person(cx, cy, s, attrs) {
  const r = 11 * s
  return `<g ${attrs}><circle cx="${cx}" cy="${cy - 14 * s}" r="${r}"/>`
    + `<path d="M${cx - 22 * s} ${cy + 22 * s}Q${cx - 22 * s} ${cy + 2 * s} ${cx} ${cy + 2 * s}Q${cx + 22 * s} ${cy + 2 * s} ${cx + 22 * s} ${cy + 22 * s}"/></g>`
}

// Shared <defs>: background vignette, two glows and the product's gradients.
export function artDefs(uid, c) {
  return `<defs>
    <radialGradient id="${uid}-bg" cx="50%" cy="50%" r="62%">
      <stop offset="0" stop-color="${c.deep}"/><stop offset="1" stop-color="${MIDNIGHT}"/>
    </radialGradient>
    <linearGradient id="${uid}-fill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="${c.light}" stop-opacity="0.32"/><stop offset="1" stop-color="${c.main}" stop-opacity="0.08"/>
    </linearGradient>
    <linearGradient id="${uid}-solid" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="${c.light}"/><stop offset="1" stop-color="${c.main}"/>
    </linearGradient>
    <linearGradient id="${uid}-line" gradientUnits="userSpaceOnUse" x1="300" y1="0" x2="1300" y2="0">
      <stop offset="0" stop-color="${c.main}" stop-opacity="0"/><stop offset="0.5" stop-color="${c.light}"/><stop offset="1" stop-color="${c.main}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="${uid}-pool" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="${c.light}" stop-opacity="0.75"/><stop offset="1" stop-color="${c.main}" stop-opacity="0"/>
    </radialGradient>
    <filter id="${uid}-glow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="${uid}-haze" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="16"/></filter>
    <filter id="${uid}-dof" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="1.4"/></filter>
  </defs>`
}

// The frame every product shares: vignette plus a faint field of dots near the
// edges, so the stage never reads as an empty rectangle.
export function artFrame(uid, seed) {
  const rnd = seeded(seed)
  let dots = ''
  for (let i = 0; i < 70; i += 1) {
    const edge = rnd() < 0.5
    const x = edge ? (rnd() < 0.5 ? 60 + rnd() * 200 : 1340 + rnd() * 200) : 60 + rnd() * 1480
    const y = edge ? 60 + rnd() * 780 : (rnd() < 0.5 ? 50 + rnd() * 90 : 760 + rnd() * 90)
    dots += `<circle cx="${x.toFixed(0)}" cy="${y.toFixed(0)}" r="${(0.8 + rnd() * 1.4).toFixed(1)}" opacity="${(0.15 + rnd() * 0.35).toFixed(2)}"/>`
  }
  // data-depth="far": the parallax layer; slightly out of focus (depth of field).
  return `<rect width="${ART_W}" height="${ART_H}" fill="url(#${uid}-bg)"/><g data-p="field" data-depth="far" fill="#9FB4D9" filter="url(#${uid}-dof)">${dots}</g>`
}
