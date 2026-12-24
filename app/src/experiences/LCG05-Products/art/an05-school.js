// AN05 · eSchoolPROS · golden yellow. Owner story (2026-12-23): "Unified
// Academic Operations". 0–2 s a student record, an academic calendar, an
// attendance register and assignment documents appear separately. 2–4 s the
// calendar fills with scheduled classes, attendance activates and assignments
// link to the student record. 4–6 s completed assignments feed progress
// indicators, administrative information synchronises and a consolidated
// progress report assembles. 6–8 s a notification reaches a smartphone and the
// whole academic system is connected.
// Primary object: the academic information system. Motion: organisation and
// communication. Excluded: books, campus buildings, graduation caps, people.
import { ART_T, artDefs, artFrame, roundRect } from './common'
import { calCell, calendar, calSize, device, hold, keyLight, lines, mgDefs, panel, sceneDefs, signal, tick, travel } from './scene'

const C = { main: '#FFD05B', light: '#FFF1CC', deep: '#2A2210' }
const REC = { x: 290, y: 190, w: 190, h: 190 }
const CAL = { x: 656, y: 176, cols: 5, rows: 3, cell: 34, gap: 8 }
const [CAL_W, CAL_H] = calSize(CAL.cols, CAL.rows, CAL.cell, CAL.gap)
const CLASSES = [[0, 0], [2, 0], [4, 0], [1, 1], [3, 1], [0, 2], [2, 2], [4, 2]] // scheduled cells
const ATT = { x: 1110, y: 190, w: 200, h: 190 }
const DOCS = { x: 300, y: 470, w: 140, h: 170 }
const REP = { x: 600, y: 440, w: 330, h: 210 }
const PROG = [0.82, 0.64, 0.9]
const PH = { x: 1160, y: 440, w: 112, h: 214 }
const PHC = [PH.x + PH.w / 2, PH.y + 96]
const CENTER = {
  rec: [REC.x + REC.w / 2, REC.y + REC.h / 2],
  cal: [CAL.x + CAL_W / 2, CAL.y + CAL_H / 2],
  att: [ATT.x + ATT.w / 2, ATT.y + ATT.h / 2],
  docs: [DOCS.x + DOCS.w / 2, DOCS.y + DOCS.h / 2],
  rep: [REP.x + REP.w / 2, REP.y + REP.h / 2],
  ph: [PH.x + PH.w / 2, PH.y + PH.h / 2],
}
const curve = ([x1, y1], [x2, y2]) => `M${x1} ${y1}C${(x1 + x2) / 2} ${y1} ${(x1 + x2) / 2} ${y2} ${x2} ${y2}`
// The links between the parts once everything is connected.
const NET = [
  curve([REC.x + REC.w, REC.y + 70], [CAL.x, CAL.y + 70]),
  curve([CAL.x + CAL_W, CAL.y + 70], [ATT.x, ATT.y + 70]),
  curve([ATT.x + 40, ATT.y + ATT.h], [REP.x + REP.w, REP.y + 60]),
  curve([REP.x + REP.w, REP.y + 160], [PH.x, PH.y + 140]), // never perfectly flat: a glow filter on a zero-height line draws nothing
  curve([DOCS.x + DOCS.w, DOCS.y + 80], [REP.x, REP.y + 100]),
]
const DOC_TO_REC = `M${DOCS.x + 60} ${DOCS.y}C${DOCS.x + 60} ${DOCS.y - 40} ${REC.x + 90} ${REC.y + REC.h + 40} ${REC.x + 90} ${REC.y + REC.h}`
const DOC_TO_REP = NET[4]
const REP_TO_PH = NET[3]

function studentRecord(uid) {
  const { x, y, w, h } = REC
  const [ex, ey] = [x + 44, y + 64]
  return `<g data-p="part">${panel(uid, x, y, w, h, 14)}
    <path d="M${ex} ${ey - 26}L${ex + 22} ${ey - 14}V${ey + 12}L${ex} ${ey + 26}L${ex - 22} ${ey + 12}V${ey - 14}Z" fill="${C.main}" fill-opacity="0.25" stroke="${C.main}" stroke-width="2.5"/>
    <path d="M${ex} ${ey - 12}L${ex + 4} ${ey - 3}L${ex + 13} ${ey - 2}L${ex + 6} ${ey + 4}L${ex + 8} ${ey + 13}L${ex} ${ey + 8}L${ex - 8} ${ey + 13}L${ex - 6} ${ey + 4}L${ex - 13} ${ey - 2}L${ex - 4} ${ey - 3}Z" fill="${C.main}"/>
    ${lines(x + 80, y + 46, [84, 60, 72], C.light, 14)}
    ${lines(x + 22, y + 112, [146, 120, 136, 96], C.light, 15)}
    <g data-p="sync" transform="translate(${x + w - 26} ${y + 24})"><path d="M-9 -2A9 9 0 0 1 7 -6M9 2A9 9 0 0 1 -7 6" fill="none" stroke="${C.light}" stroke-width="2.5" stroke-linecap="round"/>
      <path d="M7 -12V-5H0M-7 12V5H0" fill="none" stroke="${C.light}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></g>
  </g>`
}

function academicCalendar(uid) {
  const { x, y, cols, rows, cell, gap } = CAL
  const cls = CLASSES.map(([k, r], i) => {
    const [cx, cy] = calCell(x, y, cell, gap, k, r)
    return `<rect data-p="cls" data-dy="${-40 - r * 30}" x="${cx}" y="${cy}" width="${cell}" height="${cell}" rx="5" fill="${C.main}" fill-opacity="${[0.95, 0.6, 0.8][i % 3]}"/>`
  }).join('')
  return `<g data-p="part">${calendar(uid, C, x, y, cols, rows, cell, gap, 'cal')}<g data-p="cls-set">${cls}</g></g>`
}

function attendance(uid) {
  const { x, y, w, h } = ATT
  let rows = ''
  for (let i = 0; i < 5; i += 1) {
    const ry = y + 46 + i * 27
    rows += `<rect x="${x + 22}" y="${ry}" width="18" height="18" rx="4" fill="none" stroke="${C.light}" stroke-opacity="0.45" stroke-width="2"/>
      <rect data-p="att-box" x="${x + 22}" y="${ry}" width="18" height="18" rx="4" fill="${C.main}" opacity="0"/>
      <path data-p="att-tick" d="${tick(x + 31, ry + 9, 0.5)}" fill="none" stroke="${C.deep}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
      <rect x="${x + 52}" y="${ry + 6}" width="${[110, 86, 98, 120, 76][i]}" height="6" rx="3" fill="${C.light}" opacity="0.35"/>`
  }
  return `<g data-p="part">${panel(uid, x, y, w, h, 14)}<rect x="${x + 22}" y="${y + 18}" width="70" height="8" rx="4" fill="${C.main}" opacity="0.5"/>${rows}</g>`
}

function documents(uid) {
  const { x, y, w, h } = DOCS
  const doc = (dx, dy, i) => `<g data-p="doc"><path d="M${x + dx} ${y + dy + 10}Q${x + dx} ${y + dy} ${x + dx + 10} ${y + dy}H${x + dx + w - 34}L${x + dx + w} ${y + dy + 34}V${y + dy + h - 10}Q${x + dx + w} ${y + dy + h} ${x + dx + w - 10} ${y + dy + h}H${x + dx + 10}Q${x + dx} ${y + dy + h} ${x + dx} ${y + dy + h - 10}Z" fill="url(#${uid}-panel)" stroke="url(#${uid}-rim)" stroke-width="1.5"/>
    <path d="M${x + dx + w - 34} ${y + dy}V${y + dy + 34}H${x + dx + w}" fill="${C.main}" fill-opacity="0.25" stroke="url(#${uid}-rim)" stroke-width="1.5"/>
    ${lines(x + dx + 20, y + dy + 48, [86, 96, 70, 90, 60], C.light, 16)}
    <circle data-p="doc-check" cx="${x + dx + w - 30}" cy="${y + dy + h - 30}" r="15" fill="${C.main}" opacity="0"/>
    <path data-p="doc-tick" d="${tick(x + dx + w - 30, y + dy + h - 30, 0.6)}" fill="none" stroke="${C.deep}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
    ${i === 1 ? `<circle data-p="doc-link" cx="${x + dx + 60}" cy="${y + dy}" r="6" fill="${C.light}" opacity="0"/>` : ''}</g>`
  return `<g data-p="part">${doc(22, -18, 0)}${doc(0, 0, 1)}</g>`
}

function report(uid) {
  const { x, y, w, h } = REP
  const bars = PROG.map((v, i) => `<rect x="${x + 24}" y="${y + 52 + i * 34}" width="170" height="14" rx="7" fill="${C.light}" opacity="0.08"/>
    <rect data-p="prog" x="${x + 24}" y="${y + 52 + i * 34}" width="${170 * v}" height="14" rx="7" fill="url(#${uid}-solid)"/>`).join('')
  const [rx, ry] = [x + w - 64, y + 86]
  return `<g data-p="part">${panel(uid, x, y, w, h, 16)}<rect x="${x + 24}" y="${y + 20}" width="90" height="8" rx="4" fill="${C.main}" opacity="0.5"/>
    ${bars}
    <circle cx="${rx}" cy="${ry}" r="36" fill="none" stroke="${C.light}" stroke-opacity="0.12" stroke-width="10"/>
    <circle data-p="rep-ring" cx="${rx}" cy="${ry}" r="36" fill="none" stroke="${C.main}" stroke-width="10" stroke-linecap="round" transform="rotate(-90 ${rx} ${ry})"/>
    <g data-p="rep-row">${lines(x + 24, y + 164, [200, 150], C.light, 16)}</g>
    <path data-p="rep-tick" d="${tick(rx, ry, 1)}" fill="none" stroke="${C.light}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
  </g>`
}

function smartphone(uid) {
  const { x, y, w, h } = PH
  const [bx, by] = PHC
  return `<g data-p="part">
    ${device(uid, roundRect(x, y, w, h, 22))}
    <path d="${roundRect(x + 8, y + 12, w - 16, h - 24, 15)}" fill="#120F08"/>
    <path data-p="ph-screen" d="${roundRect(x + 8, y + 12, w - 16, h - 24, 15)}" fill="url(#${uid}-screen)" opacity="0.08"/>
    <rect x="${x + w / 2 - 14}" y="${y + 18}" width="28" height="5" rx="2.5" fill="#2A2415"/>
    <g data-p="bubble"><path d="M${bx - 32} ${by - 22}H${bx + 32}Q${bx + 40} ${by - 22} ${bx + 40} ${by - 14}V${by + 10}Q${bx + 40} ${by + 18} ${bx + 32} ${by + 18}H${bx - 12}L${bx - 24} ${by + 30}V${by + 18}H${bx - 32}Q${bx - 40} ${by + 18} ${bx - 40} ${by + 10}V${by - 14}Q${bx - 40} ${by - 22} ${bx - 32} ${by - 22}Z" fill="${C.main}"/>
      <circle cx="${bx - 14}" cy="${by - 2}" r="4" fill="${C.deep}"/><circle cx="${bx}" cy="${by - 2}" r="4" fill="${C.deep}"/><circle cx="${bx + 14}" cy="${by - 2}" r="4" fill="${C.deep}"/></g>
    ${lines(x + 22, y + 150, [68, 50], C.light, 14, 'data-p="ph-line"')}
    <circle data-p="ph-ring" cx="${bx}" cy="${by}" r="40" fill="none" stroke="${C.light}" stroke-width="2.5" opacity="0"/>
  </g>`
}

export const AN05 = {
  id: 'AN05',
  color: C,
  duration: 8,

  markup(uid) {
    const net = NET.map((d) => `<path data-p="net" d="${d}" fill="none" stroke="${C.main}" stroke-width="2.5" stroke-linecap="round" opacity="0.75" filter="url(#${uid}-glow)"/>`).join('')
    const nodes = Object.values(CENTER).map(([x, y]) => `<circle data-p="node" cx="${x}" cy="${y}" r="70" fill="${C.main}" opacity="0"/>`).join('')
    const sigs = Array.from({ length: 6 }, () => signal(uid, C, 'sig', 4.5)).join('')
    return `${artDefs(uid, C)}${sceneDefs(uid)}${mgDefs(uid, C)}
    ${artFrame(uid, 5)}
    <g data-p="art" transform="${ART_T}">
      ${keyLight(uid, 780, 420, 520, 320)}
      <g filter="url(#${uid}-blur12)">${nodes}</g>
      ${net}
      <path data-p="d2r" d="${DOC_TO_REC}" fill="none" stroke="${C.main}" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="3 7"/>
      <path data-p="d2p" d="${DOC_TO_REP}" fill="none" stroke="none"/>
      <path data-p="r2p" d="${REP_TO_PH}" fill="none" stroke="none"/>
      ${studentRecord(uid)}${academicCalendar(uid)}${attendance(uid)}${documents(uid)}${report(uid)}${smartphone(uid)}
      ${sigs}
    </g>
    <rect width="1600" height="900" fill="url(#${uid}-edge)" pointer-events="none"/>`
  },

  intro(gsap, q) {
    const tl = gsap.timeline({ paused: true, defaults: { ease: 'power2.out' } })
    tl.set(q('[data-p="net"], [data-p="d2r"], [data-p="att-tick"], [data-p="doc-tick"], [data-p="rep-ring"], [data-p="rep-tick"]'), { drawSVG: '0%' }, 0)
      .set(q('[data-p="cls"]'), { opacity: 0, y: (i, el) => Number(el.dataset.dy) }, 0)
      .set(q('[data-p="prog"]'), { scaleX: 0, transformOrigin: '0% 50%' }, 0)
      .set(q('[data-p="rep-row"], [data-p="bubble"]'), { opacity: 0 }, 0)
      // 0–2 s: the academic parts appear on their own.
      .fromTo(q('[data-p="key"]'), { opacity: 0.3 }, { opacity: 1, duration: 1.2 }, 0)
      .fromTo(q('[data-p="part"]'), { opacity: 0, y: 22 }, { opacity: 1, y: 0, duration: 0.6, stagger: 0.22, ease: 'power3.out' }, 0.05)
      // 2–4 s: classes fill the calendar, attendance activates, assignments
      // link to the student record.
      .to(q('[data-p="cls"]'), { opacity: 1, y: 0, duration: 0.45, stagger: 0.08, ease: 'back.out(1.4)' }, 2.0)
      .to(q('[data-p="att-box"]'), { opacity: 1, duration: 0.15, stagger: 0.14 }, 2.4)
      .to(q('[data-p="att-tick"]'), { drawSVG: '0% 100%', duration: 0.2, stagger: 0.14 }, 2.45)
      .to(q('[data-p="doc-link"]'), { opacity: 1, duration: 0.2 }, 3.1)
      .to(q('[data-p="d2r"]'), { drawSVG: '0% 100%', duration: 0.6, ease: 'power2.inOut' }, 3.15)
      // 4–6 s: completed assignments feed progress; admin data synchronises;
      // the progress report assembles.
      .to(q('[data-p="doc-check"]'), { opacity: 1, duration: 0.2, stagger: 0.15 }, 4.0)
      .to(q('[data-p="doc-tick"]'), { drawSVG: '0% 100%', duration: 0.25, stagger: 0.15 }, 4.05)
    travel(tl, q('[data-p="sig"]').slice(0, 3), q('[data-p="d2p"]'), 4.3, 0.6, 0.15)
    tl.to(q('[data-p="prog"]'), { scaleX: 1, duration: 0.7, stagger: 0.12, ease: 'power3.out' }, 4.7)
      .fromTo(q('[data-p="sync"]'), { rotation: 0, transformOrigin: '50% 50%' }, { rotation: 360, duration: 0.9, ease: 'power2.inOut', immediateRender: false }, 4.8)
      .to(q('[data-p="rep-ring"]'), { drawSVG: '0% 100%', duration: 0.8, ease: 'power2.inOut' }, 5.0)
      .to(q('[data-p="rep-row"]'), { opacity: 1, duration: 0.3 }, 5.3)
      .to(q('[data-p="rep-tick"]'), { drawSVG: '0% 100%', duration: 0.3 }, 5.7)
    // 6–8 s: a notification reaches the smartphone; the whole system connects.
    travel(tl, q('[data-p="sig"]').slice(3, 4), q('[data-p="r2p"]'), 5.9, 0.5)
    tl.to(q('[data-p="ph-screen"]'), { opacity: 0.55, duration: 0.3 }, 6.3)
      .fromTo(q('[data-p="bubble"]'), { opacity: 0, scale: 0.4, transformOrigin: '50% 100%' }, { opacity: 1, scale: 1, duration: 0.4, ease: 'back.out(2)', immediateRender: false }, 6.35)
      .fromTo(q('[data-p="ph-ring"]'), { opacity: 0.9, scale: 0.7, transformOrigin: '50% 50%' }, { opacity: 0, scale: 1.8, duration: 0.8, immediateRender: false }, 6.4)
      .to(q('[data-p="net"]'), { drawSVG: '0% 100%', duration: 0.7, stagger: 0.1, ease: 'power2.inOut' }, 6.5)
      .to(q('[data-p="node"]'), { opacity: 0.12, duration: 0.5, stagger: 0.06 }, 6.9)
    return hold(tl)
  },

  // Ambient: calendar classes glow in turn, attendance lights pulse, progress
  // moves slightly and messages pulse along the connections.
  idle(gsap, q) {
    const tl = gsap.timeline({ paused: true, repeat: -1, defaults: { ease: 'sine.inOut' } })
    tl.fromTo(q('[data-p="cls"]'), { opacity: 1 }, { opacity: 0.5, duration: 0.5, stagger: 0.25, yoyo: true, repeat: 1 }, 0)
      .fromTo(q('[data-p="att-box"]'), { opacity: 1 }, { opacity: 0.55, duration: 0.6, stagger: 0.2, yoyo: true, repeat: 1 }, 0.3)
      .fromTo(q('[data-p="prog"]'), { scaleX: 1 }, { scaleX: 0.94, duration: 1.2, stagger: 0.2, yoyo: true, repeat: 1, transformOrigin: '0% 50%' }, 0)
      .fromTo(q('[data-p="node"]'), { opacity: 0.12 }, { opacity: 0.2, duration: 2, yoyo: true, repeat: 1 }, 0)
    travel(tl, q('[data-p="sig"]'), q('[data-p="net"]'), 0.2, 1.0, 0.6)
    return tl
  },

  bridge: {
    in: roundRect(REP.x, REP.y, REP.w, REP.h, 16), // the progress report (from AN04's bar chart)
    out: roundRect(CAL.x, CAL.y, CAL_W, CAL_H, 14), // the academic calendar (to AN01's schedule)
  },

  // A calendar with a tick (no books or caps).
  miniature: `<rect x="10" y="14" width="44" height="40" rx="6" fill="currentColor" fill-opacity="0.2" stroke="currentColor" stroke-width="2"/>
    <rect x="10" y="14" width="44" height="10" rx="4" fill="currentColor" fill-opacity="0.6"/><rect x="18" y="8" width="4" height="10" rx="2" fill="currentColor"/><rect x="42" y="8" width="4" height="10" rx="2" fill="currentColor"/>
    <path d="M22 39l7 7l13-14" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>`,
}
