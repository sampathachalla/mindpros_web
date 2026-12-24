// AN03 · eHealthPROS · mint. Owner story (2026-12-23): "Connected Healthcare
// Information". 0–2 s a luminous ECG waveform draws; medical records, lab
// results, prescriptions and diagnostics emerge separately. 2–4 s they
// organise into one digital patient record, the ECG still visible behind it.
// 4–6 s a transparent protective shield forms around the record and clinical
// workflow indicators activate. 6–8 s the information expands into connected
// clinical reports and analytics.
// Primary object: the protected patient record. Motion: integration and protection.
import { ART_T, artDefs, artFrame, roundRect, smoothPath } from './common'
import { hold, keyLight, lines, mgDefs, panel, sceneDefs, tick } from './scene'

const C = { main: '#54E2B2', light: '#D4FBEC', deep: '#0A2A2C' }
const Y = 450
const REC = { x: 680, y: 270, w: 240, h: 320 }
const ROW_Y = [334, 394, 454, 514]
const SRC = [ // medical record, lab result, prescription, diagnostics
  { x: 300, y: 170, kind: 'record' },
  { x: 1170, y: 170, kind: 'lab' },
  { x: 300, y: 580, kind: 'rx' },
  { x: 1170, y: 580, kind: 'scan' },
]
const SW = 130
const SH = 140
const SHIELD = `M800 214L982 262V440C982 566 898 628 800 672C702 628 618 566 618 440V262Z`
const STEPS = [720, 800, 880]
const REPORTS = [
  { x: 290, y: 240, kind: 'bars' },
  { x: 290, y: 480, kind: 'doc' },
  { x: 1110, y: 240, kind: 'donut' },
  { x: 1110, y: 480, kind: 'trend' },
]
const RW = 200
const RH = 136

// An ECG trace from x0 to x1 on baseline y: P wave, QRS spike and T wave.
function ecg(x0, x1, y, beat = 160) {
  let d = `M${x0} ${y}`
  for (let x = x0; x + beat <= x1; x += beat) {
    d += `H${x + 40}Q${x + 50} ${y - 14} ${x + 60} ${y}H${x + 72}L${x + 78} ${y + 12}L${x + 88} ${y - 66}L${x + 98} ${y + 34}L${x + 106} ${y}H${x + 120}Q${x + 134} ${y - 22} ${x + 148} ${y}H${x + beat}`
  }
  return `${d}H${x1}`
}
const ECG = ecg(240, 1360, Y)

// The icon of each kind of medical information, centred on (cx, cy).
function icon(kind, cx, cy, s = 1) {
  const S = (v) => v * s
  if (kind === 'record') {
    return `<rect x="${cx - S(9)}" y="${cy - S(22)}" width="${S(18)}" height="${S(44)}" rx="${S(4)}" fill="${C.main}"/><rect x="${cx - S(22)}" y="${cy - S(9)}" width="${S(44)}" height="${S(18)}" rx="${S(4)}" fill="${C.main}"/>`
  }
  if (kind === 'lab') {
    return `<g transform="rotate(20 ${cx} ${cy})"><path d="M${cx - S(9)} ${cy - S(26)}H${cx + S(9)}V${cy + S(14)}A${S(9)} ${S(9)} 0 0 1 ${cx - S(9)} ${cy + S(14)}Z" fill="none" stroke="${C.light}" stroke-width="${S(3)}"/>
      <path d="M${cx - S(9)} ${cy}H${cx + S(9)}V${cy + S(14)}A${S(9)} ${S(9)} 0 0 1 ${cx - S(9)} ${cy + S(14)}Z" fill="${C.main}"/></g>`
  }
  if (kind === 'rx') {
    return `<g transform="rotate(-35 ${cx} ${cy})"><path d="${roundRect(cx - S(26), cy - S(10), S(52), S(20), S(10))}" fill="${C.light}"/><path d="M${cx} ${cy - S(10)}H${cx + S(16)}A${S(10)} ${S(10)} 0 0 1 ${cx + S(16)} ${cy + S(10)}H${cx}Z" fill="${C.main}"/></g>`
  }
  // Diagnostic scan: frame corners around a target.
  const k = S(24)
  const l = S(9)
  return `<g fill="none" stroke="${C.light}" stroke-width="${S(3)}" stroke-linecap="round">
    <path d="M${cx - k} ${cy - k + l}V${cy - k}H${cx - k + l}M${cx + k - l} ${cy - k}H${cx + k}V${cy - k + l}M${cx + k} ${cy + k - l}V${cy + k}H${cx + k - l}M${cx - k + l} ${cy + k}H${cx - k}V${cy + k - l}"/></g>
    <circle cx="${cx}" cy="${cy}" r="${S(10)}" fill="${C.main}"/>`
}

function sources(uid) {
  return SRC.map((s, i) => {
    const cx = s.x + SW / 2
    const cy = s.y + SH / 2
    // Offset that brings the card's centre onto its row in the record.
    const dx = REC.x + 40 - cx
    const dy = ROW_Y[i] + 18 - cy
    return `<g data-p="src" data-dx="${dx}" data-dy="${dy}">${panel(uid, s.x, s.y, SW, SH, 14)}
      ${icon(s.kind, cx, s.y + 52)}
      ${lines(s.x + 22, s.y + 96, [86, 60, 72], C.light, 12)}</g>`
  }).join('')
}

function record(uid) {
  const { x, y, w, h } = REC
  const rows = SRC.map((s, i) => `<g data-p="row"><rect x="${x + 22}" y="${ROW_Y[i]}" width="36" height="36" rx="8" fill="${C.main}" fill-opacity="0.14"/>
    ${icon(s.kind, x + 40, ROW_Y[i] + 18, 0.55)}${lines(x + 72, ROW_Y[i] + 8, [118, 84], C.light, 13)}</g>`).join('')
  return `<g data-p="record">
    <path d="M${x} ${y + 26}V${y - 4}Q${x} ${y - 14} ${x + 10} ${y - 14}H${x + 80}L${x + 96} ${y}" fill="url(#${uid}-panel)" stroke="url(#${uid}-rim)" stroke-width="1.5"/>
    ${panel(uid, x, y, w, h, 16)}
    <circle cx="${x + 40}" cy="${y + 32}" r="16" fill="${C.main}" opacity="0.25"/>
    ${lines(x + 66, y + 24, [110, 76], C.light, 13)}
    ${rows}
    <g data-p="lock" transform="translate(${x + w - 40} ${y + 30})"><path d="M-8 -2V-8A8 8 0 0 1 8 -8V-2" fill="none" stroke="${C.light}" stroke-width="3"/><rect x="-12" y="-3" width="24" height="18" rx="4" fill="${C.main}"/></g>
  </g>`
}

function workflow() {
  let out = `<path data-p="flow-line" d="M${STEPS[0]} 704H${STEPS[2]}" stroke="${C.light}" stroke-opacity="0.3" stroke-width="3"/>`
  STEPS.forEach((x) => {
    out += `<circle cx="${x}" cy="704" r="16" fill="#0A1A24" stroke="${C.light}" stroke-opacity="0.4" stroke-width="2"/>
      <circle data-p="step" cx="${x}" cy="704" r="16" fill="${C.main}" opacity="0"/>
      <path data-p="step-tick" d="${tick(x, 704, 0.7)}" fill="none" stroke="#0A1A24" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>`
  })
  return `<g data-p="flow">${out}</g>`
}

function report(uid, r) {
  const { x, y, kind } = r
  let body = ''
  if (kind === 'bars') {
    body = [44, 70, 56, 88, 64].map((h, i) => `<rect data-p="rbar" x="${x + 24 + i * 32}" y="${y + RH - 20 - h}" width="20" height="${h}" rx="4" fill="url(#${uid}-solid)"/>`).join('')
  } else if (kind === 'doc') {
    body = `${lines(x + 24, y + 30, [150, 120, 140, 96, 130], C.light, 16)}<circle cx="${x + RW - 34}" cy="${y + RH - 32}" r="16" fill="${C.main}"/>
      <path d="${tick(x + RW - 34, y + RH - 32, 0.7)}" fill="none" stroke="#0A1A24" stroke-width="3" stroke-linecap="round"/>`
  } else if (kind === 'donut') {
    const [cx, cy] = [x + 64, y + RH / 2 + 4]
    body = `<circle cx="${cx}" cy="${cy}" r="36" fill="none" stroke="${C.light}" stroke-opacity="0.12" stroke-width="14"/>
      <circle data-p="donut" cx="${cx}" cy="${cy}" r="36" fill="none" stroke="${C.main}" stroke-width="14" transform="rotate(-90 ${cx} ${cy})"/>
      ${lines(x + 120, y + 44, [56, 44, 50], C.light, 16)}`
  } else {
    const pts = [[24, 96], [60, 78], [92, 86], [128, 52], [170, 40]].map(([px, py]) => [x + px, y + py])
    body = `<path data-p="rtrend" d="${smoothPath(pts)}" fill="none" stroke="${C.main}" stroke-width="3" stroke-linecap="round"/>
      ${pts.map(([px, py]) => `<circle cx="${px}" cy="${py}" r="4" fill="${C.light}"/>`).join('')}`
  }
  return `<g data-p="report">${panel(uid, x, y, RW, RH, 14)}<rect x="${x + 20}" y="${y + 14}" width="60" height="7" rx="3.5" fill="${C.main}" opacity="0.5"/>${body}</g>`
}

// Connectors from the record to the four reports.
const LINKS = REPORTS.map((r) => {
  const left = r.x < 800
  const [ex, ey] = [left ? r.x + RW : r.x, r.y + RH / 2]
  const [sx, sy] = [left ? REC.x : REC.x + REC.w, ey < 450 ? REC.y + 80 : REC.y + REC.h - 80]
  return `M${sx} ${sy}C${(sx + ex) / 2} ${sy} ${(sx + ex) / 2} ${ey} ${ex} ${ey}`
})

export const AN03 = {
  id: 'AN03',
  color: C,
  duration: 8,

  markup(uid) {
    const links = LINKS.map((d) => `<path data-p="link" d="${d}" fill="none" stroke="${C.main}" stroke-width="2.5" stroke-linecap="round" filter="url(#${uid}-glow)"/>`).join('')
    return `${artDefs(uid, C)}${sceneDefs(uid)}${mgDefs(uid, C)}
    ${artFrame(uid, 3)}
    <g data-p="art" transform="${ART_T}">
      ${keyLight(uid, 800, 440, 480, 320)}
      <path data-p="ecg" d="${ECG}" fill="none" stroke="${C.main}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" filter="url(#${uid}-glow)"/>
      <circle data-p="blip" cx="0" cy="0" r="5" fill="${C.light}" filter="url(#${uid}-glow)" opacity="0"/>
      ${links}
      ${REPORTS.map((r) => report(uid, r)).join('')}
      <path data-p="shield-fill" d="${SHIELD}" fill="${C.main}" opacity="0"/>
      ${record(uid)}
      <path data-p="shield" d="${SHIELD}" fill="none" stroke="${C.light}" stroke-width="3" stroke-linejoin="round" filter="url(#${uid}-glow)"/>
      ${workflow()}
      ${sources(uid)}
    </g>
    <rect width="1600" height="900" fill="url(#${uid}-edge)" pointer-events="none"/>`
  },

  intro(gsap, q) {
    const tl = gsap.timeline({ paused: true, defaults: { ease: 'power2.out' } })
    tl.set(q('[data-p="ecg"], [data-p="shield"], [data-p="link"], [data-p="step-tick"], [data-p="donut"], [data-p="rtrend"]'), { drawSVG: '0%' }, 0)
      .set(q('[data-p="record"], [data-p="row"], [data-p="report"], [data-p="lock"], [data-p="flow"]'), { opacity: 0 }, 0)
      .set(q('[data-p="rbar"]'), { scaleY: 0, transformOrigin: '50% 100%' }, 0)
      // 0–2 s: the ECG draws; the medical information appears separately.
      .fromTo(q('[data-p="key"]'), { opacity: 0.3 }, { opacity: 1, duration: 1.2 }, 0)
      .to(q('[data-p="ecg"]'), { drawSVG: '0% 100%', duration: 1.8, ease: 'power1.inOut' }, 0.05)
      .fromTo(q('[data-p="src"]'), { opacity: 0, scale: 0.85, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: 0.5, stagger: 0.25, ease: 'back.out(1.5)' }, 0.6)
      // 2–4 s: they organise into one patient record; the ECG stays behind it.
      .fromTo(q('[data-p="record"]'), { opacity: 0, scale: 0.9, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: 0.5, immediateRender: false }, 2.0)
      .to(q('[data-p="ecg"]'), { opacity: 0.45, duration: 0.6 }, 2.2)
      .to(q('[data-p="src"]'), { x: (i, el) => Number(el.dataset.dx), y: (i, el) => Number(el.dataset.dy), scale: 0.28, duration: 0.7, stagger: 0.18, ease: 'power3.inOut' }, 2.3)
      .to(q('[data-p="src"]'), { opacity: 0, duration: 0.2, stagger: 0.18 }, 2.85)
      .to(q('[data-p="row"]'), { opacity: 1, duration: 0.3, stagger: 0.18 }, 2.9)
      // 4–6 s: the shield forms; access is controlled and workflow steps activate.
      .to(q('[data-p="shield"]'), { drawSVG: '0% 100%', duration: 0.9, ease: 'power2.inOut' }, 4.0)
      .to(q('[data-p="shield-fill"]'), { opacity: 0.1, duration: 0.6 }, 4.4)
      .fromTo(q('[data-p="lock"]'), { opacity: 0, scale: 0.4, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: 0.4, ease: 'back.out(2)', immediateRender: false }, 4.7)
      .fromTo(q('[data-p="flow"]'), { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.4, immediateRender: false }, 4.6)
      .to(q('[data-p="step"]'), { opacity: 1, duration: 0.25, stagger: 0.3 }, 5.0)
      .to(q('[data-p="step-tick"]'), { drawSVG: '0% 100%', duration: 0.25, stagger: 0.3 }, 5.1)
      // 6–8 s: the record expands into connected reports and analytics.
      .to(q('[data-p="link"]'), { drawSVG: '0% 100%', duration: 0.6, stagger: 0.08, ease: 'power2.inOut' }, 6.0)
      .fromTo(q('[data-p="report"]'), { opacity: 0, scale: 0.9, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: 0.45, stagger: 0.1, immediateRender: false }, 6.3)
      .to(q('[data-p="rbar"]'), { scaleY: 1, duration: 0.5, stagger: 0.05, ease: 'power3.out' }, 6.7)
      .to(q('[data-p="donut"]'), { drawSVG: '0% 72%', duration: 0.7, ease: 'power2.inOut' }, 6.7)
      .to(q('[data-p="rtrend"]'), { drawSVG: '0% 100%', duration: 0.7, ease: 'power2.inOut' }, 6.8)
      .to(q('[data-p="ecg"]'), { opacity: 0.7, duration: 0.6 }, 6.9)
    return hold(tl)
  },

  // Ambient: a pulse runs along the ECG, the shield glows, record rows and
  // analytics move gently.
  idle(gsap, q) {
    const tl = gsap.timeline({ paused: true, repeat: -1, defaults: { ease: 'sine.inOut' } })
    const ecgPath = q('[data-p="ecg"]')[0]
    tl.set(q('[data-p="blip"]'), { opacity: 1 }, 0)
      .to(q('[data-p="blip"]'), { motionPath: { path: ecgPath, align: ecgPath, alignOrigin: [0.5, 0.5] }, duration: 3.6, ease: 'none' }, 0)
      .to(q('[data-p="blip"]'), { opacity: 0, duration: 0.2 }, 3.5)
      .fromTo(q('[data-p="shield-fill"]'), { opacity: 0.1 }, { opacity: 0.18, duration: 1.8, yoyo: true, repeat: 1 }, 0)
      .fromTo(q('[data-p="row"]'), { opacity: 1 }, { opacity: 0.65, duration: 0.6, stagger: 0.3, yoyo: true, repeat: 1 }, 0)
      .fromTo(q('[data-p="rbar"]'), { scaleY: 1 }, { scaleY: 0.86, duration: 0.9, stagger: 0.15, yoyo: true, repeat: 1, transformOrigin: '50% 100%' }, 0.3)
    return tl
  },

  bridge: {
    in: ECG, // the ECG waveform (from AN02's QR scanning line)
    out: ECG, // the ECG waveform (to AN04's trend line)
  },

  miniature: `<path d="M6 34H18C18 24 26 18 32 24C38 18 46 24 46 34C46 42 38 48 32 54C26 48 18 42 18 34M18 34H24L27 28L31 40L35 26L38 34H58" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>`,
}
