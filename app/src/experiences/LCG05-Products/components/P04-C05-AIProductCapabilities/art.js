// P04-C05 · AI Product Capabilities (LCG05). AI05, the central intelligence
// network with the five product miniatures around it (800×520), and four small
// capability drawings (320×200). Flat line drawings (art/flat.js): dark plates
// with fine light outlines and one blue accent; no gradients, shadows or
// glows. No people, no text.
import { roundRect, seeded } from '../../art/common'
import { ACCENT, INK, PLATE, plate } from '../../art/flat'

export const BLUE = { main: '#429BFF', light: '#CFE4FF', deep: '#0C1D3F' }
export const GOLD = '#FFD05B' // eSchoolPROS accent, the colour the network arrives in

const CX = 400
const CY = 260
// Miniature slots on an ellipse around the core.
export const SLOTS = [-90, -18, 54, 126, 198].map((a) => {
  const r = (a * Math.PI) / 180
  return [Math.round(CX + Math.cos(r) * 300), Math.round(CY + Math.sin(r) * 200)]
})

export function network(_uid, products) {
  const rnd = seeded(505)
  const nodes = []
  for (let i = 0; i < 14; i += 1) {
    const a = (i / 14) * Math.PI * 2 + rnd() * 0.3
    const r = i % 2 ? 78 + rnd() * 20 : 128 + rnd() * 26
    nodes.push([Math.round(CX + Math.cos(a) * r * 1.15), Math.round(CY + Math.sin(a) * r * 0.9)])
  }
  let edges = ''
  nodes.forEach(([x, y], i) => {
    const [x2, y2] = nodes[(i + 1) % nodes.length]
    const [x3, y3] = nodes[(i + 2) % nodes.length]
    edges += `<path data-p="edge" d="M${x} ${y}L${x2} ${y2}"/>`
    if (i % 2 === 0) edges += `<path data-p="edge" d="M${x} ${y}L${x3} ${y3}"/><path data-p="edge" d="M${x} ${y}L${CX} ${CY}"/>`
  })
  const dots = nodes.map(([x, y]) => `<circle data-p="node" cx="${x}" cy="${y}" r="3.5"/>`).join('')
  const spokes = SLOTS.map(([x, y]) => {
    const k = 0.22
    return `<path data-p="spoke" d="M${x} ${y}Q${Math.round(x + (CX - x) * 0.5 + (y - CY) * k)} ${Math.round(y + (CY - y) * 0.5 - (x - CX) * k)} ${CX} ${CY}"/>`
  }).join('')
  const minis = products.map((p, i) => {
    const [x, y] = SLOTS[i]
    return `<g data-p="mini" style="color:${p.art.color.main}">
      <circle cx="${x}" cy="${y}" r="34" fill="${PLATE}" stroke="currentColor" stroke-opacity="0.7" stroke-width="1.25"/>
      <g transform="translate(${x - 22} ${y - 22}) scale(0.6875)">${p.art.miniature}</g></g>`
  }).join('')
  const pulses = SLOTS.map(() => `<circle data-p="pulse" r="3.5" cx="0" cy="0" fill="${ACCENT}" opacity="0"/>`).join('')
  return `
    <g data-p="net" stroke="${GOLD}" fill="none">
      <g stroke-opacity="0.35" stroke-width="1">${spokes}</g>
      <g stroke-opacity="0.4" stroke-width="1">${edges}</g>
      <ellipse data-p="ring" cx="${CX}" cy="${CY}" rx="170" ry="132" stroke-opacity="0.25" stroke-dasharray="2 9"/>
      <circle data-p="ring" cx="${CX}" cy="${CY}" r="46" stroke-opacity="0.6" stroke-width="1.25"/>
    </g>
    <g data-p="dots" fill="${GOLD}">${dots}</g>
    <circle data-p="core" cx="${CX}" cy="${CY}" r="30" fill="${PLATE}" stroke="${INK}" stroke-opacity="0.7" stroke-width="1.25"/>
    <circle data-p="core-dot" cx="${CX}" cy="${CY}" r="9" fill="${ACCENT}"/>
    ${minis}
    <g>${pulses}</g>`
}

// AI01 · Approved information: documents enter a validated collection.
function ai01() {
  const docs = [0, 1, 2].map((i) => `<g data-p="doc" data-dx="${150 - i * 14}"><path d="${roundRect(22 + i * 14, 52 + i * 10, 52, 66, 3)}" fill="${PLATE}" stroke="${INK}" stroke-opacity="0.6" stroke-width="1.25"/>`
    + `<rect x="${32 + i * 14}" y="${66 + i * 10}" width="30" height="3" rx="1.5" fill="${INK}" fill-opacity="0.5"/><rect x="${32 + i * 14}" y="${75 + i * 10}" width="22" height="3" rx="1.5" fill="${INK}" fill-opacity="0.35"/></g>`).join('')
  return `
    ${plate(roundRect(170, 44, 120, 112, 4), 'data-p="vault"', { opacity: 0.7 })}
    <g data-p="fill-lines" fill="${INK}" fill-opacity="0.45">
      <rect x="188" y="118" width="84" height="4" rx="2"/><rect x="188" y="129" width="84" height="4" rx="2"/><rect x="188" y="140" width="84" height="4" rx="2"/>
    </g>
    ${docs}
    <g data-p="badge"><circle cx="270" cy="58" r="15" fill="${PLATE}" stroke="${ACCENT}" stroke-width="1.5"/>
      <path data-p="tick" d="M263 58l5 5l9 -10" fill="none" stroke="${INK}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>`
}

// AI02 · Defined workflows: decision pathways assemble.
function ai02() {
  return `
    <g data-p="links" fill="none" stroke="${INK}" stroke-width="1.25" stroke-opacity="0.5">
      <path data-p="link" d="M62 100H118"/><path data-p="link" d="M174 100H198V54H232"/><path data-p="link" d="M174 100H198V146H232"/>
    </g>
    <g data-p="piece" data-dx="-30"><circle cx="44" cy="100" r="18" fill="${PLATE}" stroke="${INK}" stroke-opacity="0.6" stroke-width="1.25"/><circle cx="44" cy="100" r="5" fill="${ACCENT}"/></g>
    <g data-p="piece" data-dy="-30"><path d="M146 72L174 100L146 128L118 100Z" fill="${PLATE}" stroke="${ACCENT}" stroke-width="1.5"/></g>
    <g data-p="piece" data-dx="30">${plate(roundRect(232, 36, 64, 36, 3))}<path d="M253 54l5 5l9 -10" fill="none" stroke="${INK}" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/></g>
    <g data-p="piece" data-dx="30">${plate(roundRect(232, 128, 64, 36, 3))}<path d="M256 146h16m-5 -5l5 5l-5 5" fill="none" stroke="${INK}" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/></g>
    <circle data-p="pulse" r="3.5" cx="0" cy="0" fill="${ACCENT}" opacity="0"/>`
}

// AI03 · Measurable outcomes: indicators resolve into a compact chart.
const BARS = [[70, 52], [110, 78], [150, 64], [190, 100], [230, 118]] // x, height
function ai03() {
  const rnd = seeded(303)
  const bars = BARS.map(([x, h], i) => `<rect data-p="bar" x="${x - 11}" y="${160 - h}" width="22" height="${h}" fill="${i === BARS.length - 1 ? ACCENT : PLATE}" stroke="${i === BARS.length - 1 ? ACCENT : INK}" stroke-opacity="${i === BARS.length - 1 ? 1 : 0.5}" stroke-width="1.25"/>`).join('')
  const dots = BARS.map(([x, h]) => `<circle data-p="dot" data-sx="${Math.round(30 + rnd() * 260 - x)}" data-sy="${Math.round(30 + rnd() * 120 - (160 - h))}" cx="${x}" cy="${160 - h}" r="3.5" fill="${INK}"/>`).join('')
  const trend = `M${BARS.map(([x, h]) => `${x} ${160 - h - 14}`).join('L')}`
  return `
    <path data-p="axis" d="M40 160H270M40 160V30" fill="none" stroke="${INK}" stroke-opacity="0.35" stroke-width="1.25"/>
    ${bars}
    <path data-p="trend" d="${trend}" fill="none" stroke="${INK}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    ${dots}`
}

// AI04 · Oversight: a workflow pauses at a review gate, a review lens checks
// it and an approval stamp releases it. Drawn without people (owner brief).
function ai04() {
  return `
    <path data-p="flow" d="M24 120H128" fill="none" stroke="${INK}" stroke-width="1.5" stroke-opacity="0.5"/>
    <path data-p="flow-out" d="M192 120H296" fill="none" stroke="${INK}" stroke-width="1.5" stroke-opacity="0.5"/>
    <g data-p="gate">${plate(roundRect(128, 88, 64, 64, 4), '', { opacity: 0.7 })}
      <path data-p="bar-gate" d="M140 120H180" stroke="${GOLD}" stroke-width="2" stroke-linecap="round"/></g>
    <g data-p="lens"><path d="M126 56Q160 32 194 56Q160 80 126 56Z" fill="${PLATE}" stroke="${INK}" stroke-opacity="0.7" stroke-width="1.25"/>
      <circle data-p="iris" cx="160" cy="56" r="7" fill="${ACCENT}"/></g>
    <g data-p="stamp"><circle cx="160" cy="120" r="18" fill="${PLATE}" stroke="${ACCENT}" stroke-width="1.5"/>
      <path data-p="tick" d="M152 120l5 5l10 -12" fill="none" stroke="${INK}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>
    <circle data-p="token" cx="40" cy="120" r="5" fill="${ACCENT}"/>`
}

export const CAPABILITY_ART = [ai01, ai02, ai03, ai04]
