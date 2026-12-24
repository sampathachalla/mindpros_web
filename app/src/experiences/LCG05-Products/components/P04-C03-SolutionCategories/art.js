// P04-C03 · Solution Categories (LCG05). Three flat line drawings in a 480×300
// space (art/flat.js): dark plates with fine light outlines and one blue
// accent; no gradients, shadows or glows. Elements carry data-p names for
// animation.gsap.js; nothing here holds text.
import { roundRect } from '../../art/common'
import { ACCENT, INK, PLATE, plate } from '../../art/flat'

export const BLUE = { main: '#429BFF', light: '#CFE4FF', deep: '#0C1D3F' }

const LINK = `fill="none" stroke="${INK}" stroke-opacity="0.45" stroke-width="1.25"`

function pulses(n) {
  let s = ''
  for (let i = 0; i < n; i += 1) s += `<circle data-p="pulse" r="3" cx="0" cy="0" fill="${ACCENT}" opacity="0"/>`
  return `<g>${s}</g>`
}

// SOL01 · AI-enabled workflows: a document separates into connected nodes, a
// workflow forms and an approval seal completes it.
const DOC = { x: 36, y: 86, w: 96, h: 128 }
const DOC_LINES = [[112, 64], [128, 52], [144, 60], [160, 40]] // y, width
export const SOL01_NODES = [[210, 92], [210, 208], [300, 150]]
const SEAL = [406, 150]
// Which node each flying document line becomes.
const FLY_TO = [0, 1, 2, 2]

export function sol01() {
  const lines = (attr) => DOC_LINES.map(([y, w], i) => {
    const cx = DOC.x + 16 + w / 2
    const [nx, ny] = SOL01_NODES[FLY_TO[i]]
    return `<rect ${attr} data-dx="${nx - cx}" data-dy="${ny - (y + 1.5)}" x="${DOC.x + 16}" y="${y}" width="${w}" height="3" rx="1.5"/>`
  }).join('')
  const nodes = SOL01_NODES.map(([x, y]) => `<g data-p="node"><circle cx="${x}" cy="${y}" r="14" fill="${PLATE}" stroke="${INK}" stroke-opacity="0.6" stroke-width="1.25"/>`
    + `<circle data-p="core" cx="${x}" cy="${y}" r="4" fill="${ACCENT}"/></g>`).join('')
  const links = [
    'M132 130C170 130 175 92 196 92',
    'M132 170C170 170 175 208 196 208',
    'M224 92C262 92 262 150 286 150',
    'M224 208C262 208 262 150 286 150',
    `M314 150H${SEAL[0] - 34}`,
  ].map((d) => `<path data-p="link" d="${d}"/>`).join('')
  return `
    <g data-p="doc">
      ${plate(roundRect(DOC.x, DOC.y, DOC.w, DOC.h, 4))}
      <path d="M${DOC.x + 70} ${DOC.y}V${DOC.y + 20}H${DOC.x + 96}" fill="none" stroke="${INK}" stroke-opacity="0.4" stroke-width="1.25"/>
      <g fill="${INK}" fill-opacity="0.35">${lines('data-p="dl"')}</g>
    </g>
    <g data-p="links" ${LINK}>${links}</g>
    ${nodes}
    <g fill="${INK}">${lines('data-p="fly"')}</g>
    <g data-p="seal">
      <circle data-p="seal-glow" cx="${SEAL[0]}" cy="${SEAL[1]}" r="42" fill="none" stroke="${ACCENT}" stroke-opacity="0.35" stroke-width="1"/>
      <circle data-p="seal-ring" cx="${SEAL[0]}" cy="${SEAL[1]}" r="32" fill="${PLATE}" stroke="${ACCENT}" stroke-width="1.5"/>
      <path data-p="check" d="M${SEAL[0] - 12} ${SEAL[1] + 1}l8 8l16 -18" fill="none" stroke="${INK}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    </g>
    ${pulses(5)}`
}

// SOL02 · Government digital services: blueprint lines draw a civic building,
// then connect it to two departments, reporting and controls.
export function sol02() {
  let grid = ''
  for (let x = 20; x < 480; x += 20) grid += `M${x} 0V300`
  for (let y = 20; y < 300; y += 20) grid += `M0 ${y}H480`
  const cols = [192, 224, 256, 288].map((x) => `<rect data-p="bp" x="${x - 5}" y="150" width="10" height="58"/>`).join('')
  const node = (x, y, inner) => `<g data-p="dept">${plate(roundRect(x, y, 72, 44, 3))}${inner}</g>`
  const docLines = (x, y) => `<g fill="${INK}" fill-opacity="0.45"><rect x="${x + 14}" y="${y + 13}" width="44" height="3" rx="1.5"/><rect x="${x + 14}" y="${y + 21}" width="32" height="3" rx="1.5"/><rect x="${x + 14}" y="${y + 29}" width="38" height="3" rx="1.5"/></g>`
  const bars = (x, y) => [[0, 14], [12, 22], [24, 10], [36, 28]].map(([dx, h], i) => `<rect data-p="bar" x="${x + 16 + dx}" y="${y + 36 - h}" width="6" height="${h}" fill="${i === 3 ? ACCENT : INK}" fill-opacity="${i === 3 ? 1 : 0.5}"/>`).join('')
  const lock = (x, y) => `<g data-p="lock"><path data-p="shackle" d="M${x + 30} ${y + 21}v-5a6 6 0 0 1 12 0v5" fill="none" stroke="${INK}" stroke-opacity="0.8" stroke-width="1.5"/>`
    + `<rect x="${x + 26}" y="${y + 20}" width="20" height="14" rx="2" fill="none" stroke="${ACCENT}" stroke-width="1.5"/></g>`
  const links = [
    'M156 170H134V92H112',
    'M156 192H134V212H112',
    'M324 170H346V92H368',
    'M324 192H346V212H368',
  ].map((d) => `<path data-p="link" d="${d}"/>`).join('')
  return `
    <path data-p="grid" d="${grid}" stroke="${INK}" stroke-opacity="0.05" stroke-width="1"/>
    <g data-p="guides" fill="none" stroke="${INK}" stroke-opacity="0.3" stroke-width="1" stroke-dasharray="3 5">
      <path data-p="guide" d="M240 72V236"/><path data-p="guide" d="M132 138H348"/><path data-p="guide" d="M132 216H348"/>
    </g>
    <path data-p="fill" d="M160 138L240 96L320 138ZM164 138H316V150H164ZM156 208H324V216H156ZM148 216H332V224H148Z" fill="${PLATE}"/>
    <g data-p="building" fill="none" stroke="${INK}" stroke-opacity="0.85" stroke-width="1.25" stroke-linejoin="round">
      <path data-p="bp" d="M160 138L240 96L320 138Z"/>
      <rect data-p="bp" x="164" y="138" width="152" height="12"/>
      ${cols}
      <rect data-p="bp" x="156" y="208" width="168" height="8"/>
      <rect data-p="bp" x="148" y="216" width="184" height="8"/>
      <circle data-p="bp" cx="240" cy="121" r="7" stroke="${ACCENT}" stroke-opacity="1"/>
    </g>
    <g data-p="links" ${LINK}>${links}</g>
    ${node(40, 70, docLines(40, 70))}
    ${node(40, 190, docLines(40, 190))}
    ${node(368, 70, bars(368, 70))}
    ${node(368, 190, lock(368, 190))}
    ${pulses(4)}`
}

// SOL03 · Enterprise applications: independent modules connect through
// operational paths, with permission symbols and communication signals.
export const SOL03_MODULES = [
  { c: [88, 88], dx: -40, dy: -30, r: -14 },
  { c: [240, 68], dx: 10, dy: -50, r: 10 },
  { c: [392, 98], dx: 46, dy: -24, r: 16 },
  { c: [138, 224], dx: -36, dy: 40, r: 12 },
  { c: [328, 224], dx: 30, dy: 44, r: -10 },
]

function moduleIcon(i, x, y) {
  const f = `fill="${INK}" fill-opacity="0.6"`
  if (i === 0) return `<rect x="${x - 14}" y="${y + 2}" width="5" height="10" ${f}/><rect x="${x - 3}" y="${y - 6}" width="5" height="18" ${f}/><rect x="${x + 8}" y="${y - 12}" width="5" height="24" fill="${ACCENT}"/>`
  if (i === 1) return [[-12, -12], [2, -12], [-12, 2], [2, 2]].map(([dx, dy], k) => `<rect x="${x + dx}" y="${y + dy}" width="10" height="10" ${k === 0 ? `fill="${ACCENT}"` : f}/>`).join('')
  if (i === 2) return [-9, 0, 9].map((dy) => `<circle cx="${x - 10}" cy="${y + dy}" r="2" ${f}/><rect x="${x - 4}" y="${y + dy - 1.5}" width="18" height="3" ${f}/>`).join('')
  if (i === 3) return `<circle cx="${x}" cy="${y}" r="9" fill="none" stroke="${INK}" stroke-opacity="0.6" stroke-width="3" stroke-dasharray="4.2 2.9"/><circle cx="${x}" cy="${y}" r="3" fill="${ACCENT}"/>`
  return `<path d="M${x - 13} ${y - 10}h26v16h-14l-7 6v-6h-5z" fill="none" stroke="${INK}" stroke-opacity="0.7" stroke-width="1.25"/>`
}

export function sol03() {
  const mods = SOL03_MODULES.map(({ c: [x, y], dx, dy, r }, i) => `<g data-p="module" data-dx="${dx}" data-dy="${dy}" data-r="${r}">`
    + `${plate(roundRect(x - 28, y - 28, 56, 56, 4))}${moduleIcon(i, x, y)}</g>`).join('')
  const links = [
    'M116 88H176V68H212',
    'M268 68H330V98H364',
    'M88 116V224H110',
    'M166 224H300',
    'M392 126V224H356',
    'M240 96V160H328V196',
  ].map((d) => `<path data-p="link" d="${d}"/>`).join('')
  const badge = (x, y, inner) => `<g data-p="badge"><circle cx="${x}" cy="${y}" r="12" fill="${PLATE}" stroke="${ACCENT}" stroke-width="1.25"/>${inner}</g>`
  const lockGlyph = (x, y) => `<path d="M${x - 4} ${y - 1}v-3a4 4 0 0 1 8 0v3" fill="none" stroke="${INK}" stroke-width="1.4"/><rect x="${x - 5}" y="${y - 1}" width="10" height="7" rx="1" fill="${INK}"/>`
  const keyGlyph = (x, y) => `<circle cx="${x - 3}" cy="${y}" r="3.5" fill="none" stroke="${INK}" stroke-width="1.4"/><path d="M${x} ${y}h7m-2 0v3" fill="none" stroke="${INK}" stroke-width="1.4" stroke-linecap="round"/>`
  const waves = [10, 18, 26].map((r) => `<path data-p="wave" d="M${420 - r * 0.7} ${70 - r * 0.7}A${r} ${r} 0 0 1 ${420 + r * 0.7} ${70 - r * 0.7}" transform="rotate(45 420 70)" fill="none" stroke="${INK}" stroke-opacity="0.7" stroke-width="1.25" stroke-linecap="round"/>`).join('')
  return `
    <g data-p="links" ${LINK}>${links}</g>
    ${mods}
    ${badge(233, 224, lockGlyph(233, 222))}
    ${badge(284, 160, keyGlyph(284, 160))}
    <g data-p="waves">${waves}</g>
    ${pulses(6)}`
}

export const ILLUSTRATIONS = [sol01, sol02, sol03]
