// LCG05 · motion-graphics kit shared by the five product animations.
// Owner brief (2026-12-23, "LCG05 — Five Cinematic Product Stories"): premium
// enterprise 2D motion graphics on midnight navy with the product's accent
// light. Generic conceptual objects only: no people, no embedded text, numbers
// or logos, and no invented product interfaces.
// Like common.js, the HyperFrames build inlines this file as a plain script.
import { roundRect, seeded } from './common'

// Soft blur filters and the edge vignette used by every product's <defs>.
export function sceneDefs(uid) {
  return `<defs>
    <filter id="${uid}-soft" x="-50%" y="-200%" width="200%" height="500%"><feGaussianBlur stdDeviation="4"/></filter>
    <filter id="${uid}-blur12" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="12"/></filter>
    <radialGradient id="${uid}-edge" cx="50%" cy="50%" r="72%">
      <stop offset="0.62" stop-color="#071329" stop-opacity="0"/><stop offset="1" stop-color="#071329"/>
    </radialGradient>
  </defs>`
}

// Glass panels, the accent key light, device screens and the scan beam.
export function mgDefs(uid, c) {
  return `<defs>
    <linearGradient id="${uid}-panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#17214A" stop-opacity="0.94"/><stop offset="1" stop-color="#0A1129" stop-opacity="0.94"/></linearGradient>
    <linearGradient id="${uid}-rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${c.light}" stop-opacity="0.6"/><stop offset="0.5" stop-color="${c.main}" stop-opacity="0.18"/><stop offset="1" stop-color="${c.light}" stop-opacity="0.38"/></linearGradient>
    <radialGradient id="${uid}-key" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="${c.main}" stop-opacity="0.34"/><stop offset="0.55" stop-color="${c.main}" stop-opacity="0.08"/><stop offset="1" stop-color="${c.main}" stop-opacity="0"/></radialGradient>
    <radialGradient id="${uid}-screen" cx="50%" cy="40%" r="75%"><stop offset="0" stop-color="${c.light}" stop-opacity="0.85"/><stop offset="1" stop-color="${c.main}" stop-opacity="0.3"/></radialGradient>
    <linearGradient id="${uid}-beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${c.light}" stop-opacity="0"/><stop offset="0.5" stop-color="${c.light}"/><stop offset="1" stop-color="${c.light}" stop-opacity="0"/></linearGradient>
    <linearGradient id="${uid}-device" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1E2A55"/><stop offset="1" stop-color="#0B1230"/></linearGradient>
    <filter id="${uid}-shadow" x="-30%" y="-30%" width="160%" height="180%"><feGaussianBlur stdDeviation="9"/></filter>
    <linearGradient id="${uid}-sheen" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.13"/><stop offset="0.36" stop-color="#ffffff" stop-opacity="0.04"/>
      <stop offset="0.37" stop-color="#ffffff" stop-opacity="0"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="${uid}-floor" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="${c.main}" stop-opacity="0.10"/><stop offset="1" stop-color="${c.main}" stop-opacity="0"/>
    </linearGradient>
  </defs>`
}

// Lit glass for any outline: a soft contact shadow below, the dark glass
// body, a diagonal sheen (the reflection of the key light) and a lit rim.
// Needs mgDefs. The shape's data attributes go on the group.
export function glass(uid, d, attrs = '', { shadow = true, rim = 1.5 } = {}) {
  return `<g ${attrs}>${shadow ? `<path d="${d}" transform="translate(0 12)" fill="#01040C" opacity="0.65" filter="url(#${uid}-shadow)"/>` : ''}
    <path d="${d}" fill="url(#${uid}-panel)"/><path d="${d}" fill="url(#${uid}-sheen)"/>
    <path d="${d}" fill="none" stroke="url(#${uid}-rim)" stroke-width="${rim}"/></g>`
}

// A device body (phone, kiosk, laptop lid): contact shadow, the metal-dark
// body, the sheen and a lit rim.
export function device(uid, d, sw = 2) {
  return `<path d="${d}" transform="translate(0 14)" fill="#01040C" opacity="0.7" filter="url(#${uid}-shadow)"/>
    <path d="${d}" fill="url(#${uid}-device)"/><path d="${d}" fill="url(#${uid}-sheen)"/>
    <path d="${d}" fill="none" stroke="url(#${uid}-rim)" stroke-width="${sw}"/>`
}

// A soft reflection of the key light on the floor under a group of objects.
export function floor(uid, cx, cy, rx, ry) {
  return `<ellipse data-p="floor" cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="url(#${uid}-floor)" filter="url(#${uid}-shadow)"/>`
}

// The product's accent light: a soft pool of colour behind the main object.
export function keyLight(uid, cx, cy, rx, ry) {
  return `<ellipse data-p="key" cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="url(#${uid}-key)"/>`
}

// A glass panel (contact shadow, body, sheen, lit rim) with a thin top
// highlight where the edge catches the light.
export function panel(uid, x, y, w, h, r = 14, attrs = '') {
  return `<g ${attrs}>${glass(uid, roundRect(x, y, w, h, r))}
    <path d="M${x + r} ${y + 1.5}H${x + w - r}" stroke="#ffffff" stroke-opacity="0.24" stroke-width="1.5"/></g>`
}

// Placeholder lines (never real text): rows of rounded bars.
export function lines(x, y, widths, color, gap = 14, attrs = '') {
  return widths.map((w, i) => `<rect ${attrs} x="${x}" y="${y + i * gap}" width="${w}" height="5" rx="2.5" fill="${color}" opacity="0.35"/>`).join('')
}

// A calendar: panel, binder rings, header bar and a grid of day cells
// (data-p="<id>-cell", row by row).
export function calendar(uid, c, x, y, cols, rows, cell, gap, id, attrs = '') {
  const w = 32 + cols * cell + (cols - 1) * gap
  const h = 32 + 22 + rows * cell + (rows - 1) * gap
  let grid = ''
  for (let r = 0; r < rows; r += 1) {
    for (let k = 0; k < cols; k += 1) {
      const [cx, cy] = calCell(x, y, cell, gap, k, r)
      grid += `<rect data-p="${id}-cell" x="${cx}" y="${cy}" width="${cell}" height="${cell}" rx="4" fill="${c.light}" fill-opacity="0.06" stroke="${c.light}" stroke-opacity="0.12"/>`
    }
  }
  return `<g ${attrs}>${panel(uid, x, y, w, h, 14)}
    <rect x="${x + 16}" y="${y + 18}" width="${w - 32}" height="12" rx="4" fill="${c.main}" opacity="0.45"/>
    <rect x="${x + 40}" y="${y - 6}" width="6" height="18" rx="3" fill="${c.light}" opacity="0.6"/><rect x="${x + w - 46}" y="${y - 6}" width="6" height="18" rx="3" fill="${c.light}" opacity="0.6"/>
    ${grid}</g>`
}

// Size of a calendar built by calendar().
export const calSize = (cols, rows, cell, gap) => [32 + cols * cell + (cols - 1) * gap, 54 + rows * cell + (rows - 1) * gap]

// The top-left corner of one cell of a calendar built by calendar().
export function calCell(x, y, cell, gap, k, r) {
  return [x + 16 + k * (cell + gap), y + 46 + r * (cell + gap)]
}

// An abstract QR-style pattern: n×n modules with three finder squares
// (seeded, so it is the same on every frame). Not a readable code.
export function qr(x, y, n, m, seed, color, attrs = '') {
  const rnd = seeded(seed)
  let out = ''
  const finder = (fx, fy) => `<rect x="${fx + m * 0.35}" y="${fy + m * 0.35}" width="${m * 2.3}" height="${m * 2.3}" rx="2" fill="none" stroke="${color}" stroke-width="${m * 0.7}"/><rect x="${fx + m}" y="${fy + m}" width="${m}" height="${m}" fill="${color}"/>`
  for (let r = 0; r < n; r += 1) {
    for (let k = 0; k < n; k += 1) {
      const inFinder = (r < 3 && k < 3) || (r < 3 && k >= n - 3) || (r >= n - 3 && k < 3)
      if (!inFinder && rnd() < 0.5) out += `<rect x="${x + k * m + 0.5}" y="${y + r * m + 0.5}" width="${m - 1}" height="${m - 1}" fill="${color}"/>`
    }
  }
  return `<g ${attrs}>${out}${finder(x, y)}${finder(x + (n - 3) * m, y)}${finder(x, y + (n - 3) * m)}</g>`
}

// A signal dot that travels along a connector, hidden at rest.
export function signal(uid, c, id, r = 4.5) {
  return `<circle data-p="${id}" cx="0" cy="0" r="${r}" fill="${c.light}" filter="url(#${uid}-glow)" opacity="0"/>`
}

// A tick mark path centred on (cx, cy).
export function tick(cx, cy, s = 1) {
  return `M${cx - 10 * s} ${cy}l${7 * s} ${7 * s}l${14 * s} ${-15 * s}`
}

// Ends an intro timeline at exactly `total` seconds.
export function hold(tl, total = 8) {
  tl.to({}, { duration: 0.01 }, total - 0.01)
  return tl
}

// Sends each dot along a path (motionPath), fading in and out. Dot i uses
// paths[i % paths.length].
export function travel(tl, dots, paths, at, dur, gap = 0.12) {
  dots.forEach((d, i) => {
    const p = paths[i % paths.length]
    const t = at + i * gap
    tl.set(d, { opacity: 1 }, t)
      .to(d, { motionPath: { path: p, align: p, alignOrigin: [0.5, 0.5] }, duration: dur, ease: 'power1.inOut' }, t)
      .to(d, { opacity: 0, duration: 0.15 }, t + dur - 0.1)
    streak(tl, d, t, dur)
  })
  return tl
}

// Motion blur for a dot travelling along an aligned motion path: it stretches
// along its direction at full speed (mid-flight) and is round again at rest.
export function streak(tl, dot, at, dur, k = 2.8) {
  return tl.fromTo(dot, { scaleX: 1 }, {
    scaleX: k,
    transformOrigin: '50% 50%',
    duration: dur / 2,
    ease: 'sine.in',
    yoyo: true,
    repeat: 1,
    immediateRender: false,
  }, at)
}

// Moves elements from the offset in their data-dx / data-dy back to where
// they are drawn. setOffsets puts them at the offset first (call at time 0).
export function setOffsets(tl, els, at = 0, kx = 'dx', ky = 'dy') {
  return tl.set(els, { x: (i, el) => Number(el.dataset[kx] ?? 0), y: (i, el) => Number(el.dataset[ky] ?? 0) }, at)
}
