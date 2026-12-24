// AN04 · eDataPROS · electric orange. Owner story (2026-12-23): "From Data to
// Intelligence". 0–2 s information sources (database, cloud storage,
// spreadsheet, enterprise system) release scattered data particles. 2–4 s the
// streams converge into a central processing core and the data separates into
// organised datasets. 4–6 s the structured data becomes charts, trend lines,
// comparisons and indicators. 6–8 s a hidden pattern lights up across the
// connected charts: the whole journey from collection to insight.
// Primary object: the data processing environment. Motion: collection and
// transformation.
import { ART_T, artDefs, artFrame, roundRect, seeded, smoothPath } from './common'
import { hold, keyLight, mgDefs, panel, sceneDefs, signal, travel } from './scene'

const C = { main: '#FF914D', light: '#FFE0CC', deep: '#2A1A14' }
const KINDS = [C.main, C.light, '#FFB86B'] // particle colour by type (circle, square, triangle)
const SRC_Y = [196, 316, 436, 556]
const SRC = { x: 250, w: 120, h: 96 }
const CORE = [720, 452]
const TRAY = { x: 846, y: 386, w: 144, h: 132 }
const ROWS = [414, 452, 490]
const CARDS = {
  bars: { x: 1036, y: 246, w: 150, h: 124 },
  trend: { x: 1206, y: 246, w: 150, h: 124 },
  compare: { x: 1036, y: 396, w: 150, h: 124 },
  kpi: { x: 1206, y: 396, w: 150, h: 124 },
}
const TREND_PTS = [[22, 92], [52, 70], [80, 80], [108, 48], [132, 36]].map(([x, y]) => [CARDS.trend.x + x, CARDS.trend.y + y])
const TREND = smoothPath(TREND_PTS)
// The hidden pattern: one rising line that crosses all four charts.
const PATTERN_PTS = [[1046, 508], [1130, 470], [1196, 392], [1262, 326], [1346, 262]]
const PATTERN = smoothPath(PATTERN_PTS)

function sourceIcon(i, cx, cy) {
  if (i === 0) { // database cylinder
    return `<path d="M${cx - 26} ${cy - 18}V${cy + 18}A26 9 0 0 0 ${cx + 26} ${cy + 18}V${cy - 18}" fill="${C.main}" fill-opacity="0.3" stroke="${C.light}" stroke-width="2.5"/>
      <ellipse cx="${cx}" cy="${cy - 18}" rx="26" ry="9" fill="${C.main}" stroke="${C.light}" stroke-width="2.5"/>
      <path d="M${cx - 26} ${cy}A26 9 0 0 0 ${cx + 26} ${cy}" fill="none" stroke="${C.light}" stroke-width="2"/>`
  }
  if (i === 1) { // cloud storage
    return `<path d="M${cx - 26} ${cy + 14}A14 14 0 0 1 ${cx - 20} ${cy - 10}A18 18 0 0 1 ${cx + 12} ${cy - 14}A14 14 0 0 1 ${cx + 26} ${cy + 14}Z" fill="${C.main}" fill-opacity="0.35" stroke="${C.light}" stroke-width="2.5" stroke-linejoin="round"/>`
  }
  if (i === 2) { // spreadsheet
    let g = `<path d="${roundRect(cx - 26, cy - 22, 52, 44, 5)}" fill="${C.main}" fill-opacity="0.25" stroke="${C.light}" stroke-width="2.5"/><rect x="${cx - 26}" y="${cy - 22}" width="52" height="10" rx="4" fill="${C.main}"/>`
    for (const x of [cx - 9, cx + 8]) g += `<rect x="${x}" y="${cy - 12}" width="2" height="34" fill="${C.light}" opacity="0.6"/>`
    for (const y of [cy, cy + 11]) g += `<rect x="${cx - 26}" y="${y}" width="52" height="2" fill="${C.light}" opacity="0.6"/>`
    return g
  }
  // enterprise system: server unit
  let g = ''
  for (let k = 0; k < 3; k += 1) g += `<path d="${roundRect(cx - 28, cy - 22 + k * 15, 56, 12, 3)}" fill="${C.main}" fill-opacity="0.3" stroke="${C.light}" stroke-width="2"/><circle cx="${cx + 18}" cy="${cy - 16 + k * 15}" r="2.5" fill="${C.light}"/>`
  return g
}

function sources(uid) {
  return SRC_Y.map((y, i) => `<g data-p="src">${panel(uid, SRC.x, y, SRC.w, SRC.h, 14)}${sourceIcon(i, SRC.x + SRC.w / 2, y + SRC.h / 2)}</g>`).join('')
}

// 24 particles: type = index % 3. Each is drawn where it floats in the
// scattered cloud; data-* hold its offsets from there to its source, the core
// and its slot in the sorted datasets.
function particles(uid) {
  const rnd = seeded(404)
  const count = [0, 0, 0]
  let out = ''
  for (let i = 0; i < 24; i += 1) {
    const t = i % 3
    const px = Math.round(430 + rnd() * 170)
    const py = Math.round(236 + rnd() * 430)
    const src = SRC_Y[i % 4] + SRC.h / 2
    const slot = count[t]
    count[t] += 1
    const [tx, ty] = [TRAY.x + 18 + slot * 15, ROWS[t]]
    const data = `data-p="pt" data-sx="${SRC.x + SRC.w - 10 - px}" data-sy="${src - py}" data-kx="${CORE[0] - px}" data-ky="${CORE[1] - py}" data-tx="${tx - px}" data-ty="${ty - py}"`
    if (t === 0) out += `<circle ${data} cx="${px}" cy="${py}" r="6" fill="${KINDS[0]}"/>`
    else if (t === 1) out += `<rect ${data} x="${px - 5.5}" y="${py - 5.5}" width="11" height="11" rx="2" fill="${KINDS[1]}"/>`
    else out += `<path ${data} d="M${px} ${py - 7}L${px + 7} ${py + 5}H${px - 7}Z" fill="${KINDS[2]}"/>`
  }
  return `<g filter="url(#${uid}-glow)">${out}</g>`
}

function core(uid) {
  const [cx, cy] = CORE
  return `<g data-p="core">
    <circle cx="${cx}" cy="${cy}" r="84" fill="url(#${uid}-panel)" stroke="url(#${uid}-rim)" stroke-width="2"/>
    <circle data-p="ring1" cx="${cx}" cy="${cy}" r="100" fill="none" stroke="${C.main}" stroke-width="3" stroke-dasharray="14 10" opacity="0.7"/>
    <circle data-p="ring2" cx="${cx}" cy="${cy}" r="64" fill="none" stroke="${C.light}" stroke-width="2" stroke-dasharray="4 8" opacity="0.6"/>
    <circle data-p="core-glow" cx="${cx}" cy="${cy}" r="34" fill="${C.main}" opacity="0.35" filter="url(#${uid}-glow)"/>
    <path d="M${cx} ${cy - 22}L${cx + 19} ${cy - 11}V${cy + 11}L${cx} ${cy + 22}L${cx - 19} ${cy + 11}V${cy - 11}Z" fill="none" stroke="${C.light}" stroke-width="2.5"/>
  </g>`
}

function card(uid, k, body) {
  const { x, y, w, h } = CARDS[k]
  return `<g data-p="card">${panel(uid, x, y, w, h, 12)}<rect x="${x + 16}" y="${y + 14}" width="48" height="6" rx="3" fill="${C.main}" opacity="0.5"/>${body}</g>`
}

function charts(uid) {
  const b = CARDS.bars
  const bars = [34, 52, 44, 68, 80].map((h, i) => `<rect data-p="cbar" x="${b.x + 18 + i * 24}" y="${b.y + 110 - h}" width="16" height="${h}" rx="3" fill="url(#${uid}-solid)"/>`).join('')
  const tr = `<path data-p="ctrend" d="${TREND}" fill="none" stroke="${C.main}" stroke-width="3" stroke-linecap="round"/>`
    + TREND_PTS.map(([x, y]) => `<circle data-p="cpt" cx="${x}" cy="${y}" r="3.5" fill="${C.light}"/>`).join('')
  const c = CARDS.compare
  const cmp = [[30, 44], [46, 38], [40, 60], [56, 70]].map(([h1, h2], i) => {
    const x = c.x + 18 + i * 32
    return `<rect data-p="cbar" x="${x}" y="${c.y + 110 - h1}" width="11" height="${h1}" rx="3" fill="${C.light}" opacity="0.7"/><rect data-p="cbar" x="${x + 13}" y="${c.y + 110 - h2}" width="11" height="${h2}" rx="3" fill="${C.main}"/>`
  }).join('')
  const kp = CARDS.kpi
  const kpi = [0, 1, 2].map((i) => `<g data-p="kpi"><path d="M${kp.x + 22} ${kp.y + 48 + i * 24}l7 -9l7 9Z" fill="${C.main}"/>
    <rect x="${kp.x + 42}" y="${kp.y + 41 + i * 24}" width="${[54, 40, 64][i]}" height="6" rx="3" fill="${C.light}" opacity="0.6"/></g>`).join('')
    + `<circle cx="${kp.x + 124}" cy="${kp.y + 72}" r="16" fill="none" stroke="${C.light}" stroke-opacity="0.15" stroke-width="6"/>
    <circle data-p="kring" cx="${kp.x + 124}" cy="${kp.y + 72}" r="16" fill="none" stroke="${C.main}" stroke-width="6" transform="rotate(-90 ${kp.x + 124} ${kp.y + 72})"/>`
  return card(uid, 'bars', bars) + card(uid, 'trend', tr) + card(uid, 'compare', cmp) + card(uid, 'kpi', kpi)
}

const STREAMS = SRC_Y.map((y) => `M${SRC.x + SRC.w} ${y + SRC.h / 2}C${SRC.x + SRC.w + 160} ${y + SRC.h / 2} ${CORE[0] - 160} ${CORE[1]} ${CORE[0] - 84} ${CORE[1]}`)
  .concat([`M${CORE[0] + 84} ${CORE[1]}H${TRAY.x}`])
const LINKS = [
  `M${TRAY.x + TRAY.w} ${TRAY.y + 40}C1010 ${TRAY.y + 40} 1010 308 ${CARDS.bars.x} 308`,
  `M${TRAY.x + TRAY.w} ${TRAY.y + 92}C1010 ${TRAY.y + 92} 1010 458 ${CARDS.compare.x} 458`,
  `M${CARDS.bars.x + CARDS.bars.w} 308H${CARDS.trend.x}`,
  `M${CARDS.compare.x + CARDS.compare.w} 458H${CARDS.kpi.x}`,
]

export const AN04 = {
  id: 'AN04',
  color: C,
  duration: 8,

  markup(uid) {
    const streams = STREAMS.map((d) => `<path data-p="stream" d="${d}" fill="none" stroke="${C.main}" stroke-width="2" stroke-linecap="round" opacity="0.5"/>`).join('')
    const links = LINKS.map((d) => `<path data-p="link" d="${d}" fill="none" stroke="${C.main}" stroke-width="2" stroke-linecap="round" opacity="0.6"/>`).join('')
    const sigs = Array.from({ length: 8 }, () => signal(uid, C, 'sig', 4)).join('')
    return `${artDefs(uid, C)}${sceneDefs(uid)}${mgDefs(uid, C)}
    ${artFrame(uid, 4)}
    <g data-p="art" transform="${ART_T}">
      ${keyLight(uid, 760, 450, 520, 320)}
      ${streams}${links}
      ${sources(uid)}
      <g data-p="tray">${panel(uid, TRAY.x, TRAY.y, TRAY.w, TRAY.h, 12)}${ROWS.map((y) => `<rect x="${TRAY.x + 10}" y="${y - 10}" width="${TRAY.w - 20}" height="20" rx="6" fill="${C.light}" opacity="0.05"/>`).join('')}</g>
      ${core(uid)}
      ${charts(uid)}
      ${particles(uid)}
      <path data-p="pattern" d="${PATTERN}" fill="none" stroke="#FFF4EA" stroke-width="3.5" stroke-linecap="round" filter="url(#${uid}-glow)"/>
      ${PATTERN_PTS.slice(1).map(([x, y]) => `<circle data-p="hl" cx="${x}" cy="${y}" r="9" fill="none" stroke="#FFF4EA" stroke-width="2.5" opacity="0"/>`).join('')}
      ${sigs}
    </g>
    <rect width="1600" height="900" fill="url(#${uid}-edge)" pointer-events="none"/>`
  },

  intro(gsap, q) {
    const tl = gsap.timeline({ paused: true, defaults: { ease: 'power2.out' } })
    const pts = q('[data-p="pt"]')
    const num = (k) => (i, el) => Number(el.dataset[k])
    const pattern = q('[data-p="pattern"]')[0]
    tl.set(q('[data-p="stream"], [data-p="link"], [data-p="ctrend"], [data-p="kring"]'), { drawSVG: '0%' }, 0)
      .set(pattern, { drawSVG: '0%' }, 0)
      .set(pts, { x: num('sx'), y: num('sy'), opacity: 0, scale: 0.4, transformOrigin: '50% 50%' }, 0)
      .set(q('[data-p="core"], [data-p="tray"], [data-p="card"]'), { opacity: 0 }, 0)
      .set(q('[data-p="cbar"]'), { scaleY: 0, transformOrigin: '50% 100%' }, 0)
      .set(q('[data-p="cpt"], [data-p="kpi"]'), { opacity: 0 }, 0)
      // 0–2 s: the sources appear and release scattered particles.
      .fromTo(q('[data-p="key"]'), { opacity: 0.3 }, { opacity: 1, duration: 1.2 }, 0)
      .fromTo(q('[data-p="src"]'), { opacity: 0, x: -24 }, { opacity: 1, x: 0, duration: 0.5, stagger: 0.15, ease: 'power3.out' }, 0.05)
      .to(pts, { opacity: 1, scale: 1, x: 0, y: 0, duration: 1.0, stagger: 0.035, ease: 'power2.out' }, 0.5)
      // 2–4 s: streams converge into the core; data separates into datasets.
      .fromTo(q('[data-p="core"]'), { opacity: 0, scale: 0.6, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: 0.6, ease: 'back.out(1.5)', immediateRender: false }, 1.9)
      .to(q('[data-p="stream"]'), { drawSVG: '0% 100%', duration: 0.6, stagger: 0.06, ease: 'power2.inOut' }, 2.0)
      .fromTo(q('[data-p="ring1"]'), { rotation: 0, transformOrigin: '50% 50%' }, { rotation: 180, duration: 6, ease: 'none', immediateRender: false }, 2.0)
      .fromTo(q('[data-p="ring2"]'), { rotation: 0, transformOrigin: '50% 50%' }, { rotation: -240, duration: 6, ease: 'none', immediateRender: false }, 2.0)
      .to(pts, { x: num('kx'), y: num('ky'), scale: 0.3, duration: 0.55, stagger: 0.025, ease: 'power2.in' }, 2.3)
      .to(q('[data-p="core-glow"]'), { opacity: 0.9, scale: 1.3, transformOrigin: '50% 50%', duration: 0.3, yoyo: true, repeat: 3 }, 2.7)
      .to(q('[data-p="tray"]'), { opacity: 1, duration: 0.4 }, 2.9)
      .to(pts, { x: num('tx'), y: num('ty'), scale: 1, duration: 0.55, stagger: 0.025, ease: 'power2.out' }, 3.1)
    // 4–6 s: the datasets become charts.
    tl.to(q('[data-p="link"]'), { drawSVG: '0% 100%', duration: 0.5, stagger: 0.12, ease: 'power2.inOut' }, 4.0)
      .fromTo(q('[data-p="card"]'), { opacity: 0, scale: 0.9, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: 0.4, stagger: 0.15, immediateRender: false }, 4.1)
    travel(tl, q('[data-p="sig"]').slice(0, 4), q('[data-p="link"]'), 4.1, 0.5, 0.15)
    tl.to(q('[data-p="cbar"]'), { scaleY: 1, duration: 0.5, stagger: 0.03, ease: 'power3.out' }, 4.5)
      .to(q('[data-p="ctrend"]'), { drawSVG: '0% 100%', duration: 0.6, ease: 'power2.inOut' }, 4.7)
      .to(q('[data-p="cpt"]'), { opacity: 1, duration: 0.2, stagger: 0.08 }, 4.9)
      .to(q('[data-p="kpi"]'), { opacity: 1, duration: 0.25, stagger: 0.12 }, 5.0)
      .to(q('[data-p="kring"]'), { drawSVG: '0% 78%', duration: 0.6 }, 5.1)
      // 6–8 s: a hidden pattern lights up across every chart; the whole journey glows.
      .to(q('[data-p="card"]'), { opacity: 0.75, duration: 0.4 }, 5.9)
      .to(pattern, { drawSVG: '0% 100%', duration: 0.9, ease: 'power2.inOut' }, 6.0)
    tl.fromTo(q('[data-p="hl"]'), { opacity: 0, scale: 0.3, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: 0.35, stagger: 0.2, ease: 'back.out(2.5)', immediateRender: false }, 6.3)
      .to(q('[data-p="stream"], [data-p="link"]'), { opacity: 1, duration: 0.5 }, 6.6)
    travel(tl, q('[data-p="sig"]').slice(4), q('[data-p="stream"]'), 6.7, 0.8, 0.1)
    return hold(tl)
  },

  // Ambient: data keeps streaming, the core turns, charts breathe and the
  // insight pulses now and then.
  idle(gsap, q) {
    const tl = gsap.timeline({ paused: true, repeat: -1, defaults: { ease: 'sine.inOut' } })
    tl.fromTo(q('[data-p="ring1"]'), { rotation: 180 }, { rotation: 270, duration: 4, ease: 'none' }, 0)
      .fromTo(q('[data-p="ring2"]'), { rotation: -240 }, { rotation: -360, duration: 4, ease: 'none' }, 0)
      .fromTo(q('[data-p="pt"]'), { opacity: 1 }, { opacity: 0.55, duration: 0.5, stagger: 0.08, yoyo: true, repeat: 1 }, 0)
      .fromTo(q('[data-p="cbar"]'), { scaleY: 1 }, { scaleY: 0.88, duration: 1, stagger: 0.06, yoyo: true, repeat: 1, transformOrigin: '50% 100%' }, 0.4)
      .fromTo(q('[data-p="hl"]'), { scale: 1, transformOrigin: '50% 50%' }, { scale: 1.5, duration: 0.5, stagger: 0.15, yoyo: true, repeat: 1 }, 2.6)
    travel(tl, q('[data-p="sig"]'), q('[data-p="stream"]').concat(q('[data-p="link"]')), 0, 1.0, 0.4)
    return tl
  },

  bridge: {
    in: TREND, // the trend line (from AN03's ECG waveform)
    out: roundRect(CARDS.bars.x, CARDS.bars.y, CARDS.bars.w, CARDS.bars.h, 12), // the bar chart (to AN05's progress report)
  },

  miniature: `<rect x="10" y="34" width="8" height="18" rx="3" fill="currentColor" fill-opacity="0.7"/><rect x="21" y="26" width="8" height="26" rx="3" fill="currentColor" fill-opacity="0.7"/>
    <rect x="32" y="30" width="8" height="22" rx="3" fill="currentColor" fill-opacity="0.7"/><rect x="43" y="18" width="8" height="34" rx="3" fill="currentColor" fill-opacity="0.7"/>
    <path d="M8 26L24 18L36 22L54 10" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>`,
}
