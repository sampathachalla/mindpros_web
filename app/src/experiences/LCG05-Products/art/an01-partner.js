// AN01 · Partner Dashboard · electric blue. Owner story (2026-12-23):
// "Centralized Business Operations". 0–2 s independent operational elements
// (service queues, a scheduling calendar, task cards, workload indicators),
// some overloaded, some idle. 2–4 s a central operations console assembles and
// blue pathways connect everything into one view. 4–6 s requests organise into
// queues, tasks spread across resources, calendars synchronise and workloads
// balance. 6–8 s the whole synchronised operation is visible.
// Primary object: the operations console. Motion: coordination and balancing.
import { ART_T, artDefs, artFrame, roundRect } from './common'
import { calCell, calendar, calSize, hold, keyLight, mgDefs, panel, sceneDefs, setOffsets, signal, travel } from './scene'

const C = { main: '#429BFF', light: '#CFE4FF', deep: '#0C1D3F' }
const ALERT = '#FF7A6B'

// Central console.
const CON = { x: 610, y: 330, w: 380, h: 250 }
// Service queue: three lanes; eight requests start crammed in lane 0.
const Q = { x: 280, y: 180, w: 250, h: 160 }
const LANE_Y = [Q.y + 62, Q.y + 98, Q.y + 134]
const TOK = [[0, 0], [0, 1], [0, 2], [1, 0], [1, 1], [1, 2], [2, 0], [2, 1]] // final lane, slot
const tokXY = ([lane, slot]) => [Q.x + 22 + slot * 34, LANE_Y[lane] - 11]
// Scheduling calendar: three highlighted classes that line up in one column.
const CAL = { x: 1080, y: 176, cols: 5, rows: 3, cell: 26, gap: 7 }
const HI = [[1, 0, 3, 0], [1, 1, 0, 1], [1, 2, 4, 2]] // final col, row, start col, row
// Resources board: three columns; three task cards start stacked on column 0.
const RES = { x: 270, y: 560, w: 270, h: 160 }
const COLX = [RES.x + 24, RES.x + 104, RES.x + 184]
// Workload indicators: four bars, two overloaded and two idle.
const WL = { x: 1070, y: 560, w: 250, h: 160 }
const WL_START = [0.95, 0.18, 0.9, 0.12]
const WL_END = [0.6, 0.56, 0.62, 0.58]
const PATHS = [
  `M${Q.x + Q.w} ${Q.y + 90}C${CON.x - 40} ${Q.y + 90} ${CON.x - 50} ${CON.y + 60} ${CON.x} ${CON.y + 70}`,
  `M${CAL.x} ${CAL.y + 90}C${CON.x + CON.w + 40} ${CAL.y + 90} ${CON.x + CON.w + 50} ${CON.y + 60} ${CON.x + CON.w} ${CON.y + 70}`,
  `M${RES.x + RES.w} ${RES.y + 70}C${CON.x - 40} ${RES.y + 70} ${CON.x - 50} ${CON.y + 190} ${CON.x} ${CON.y + 180}`,
  `M${WL.x} ${WL.y + 70}C${CON.x + CON.w + 40} ${WL.y + 70} ${CON.x + CON.w + 50} ${CON.y + 190} ${CON.x + CON.w} ${CON.y + 180}`,
]

function queue(uid) {
  let lanes = ''
  for (const y of LANE_Y) lanes += `<rect x="${Q.x + 16}" y="${y + 9}" width="${Q.w - 32}" height="2" rx="1" fill="${C.light}" opacity="0.14"/>`
  const toks = TOK.map((t, i) => {
    const [x, y] = tokXY(t)
    // Start: all eight crammed into lane 0, overflowing its end.
    const sx = Q.x + 22 + i * 26
    const sy = LANE_Y[0] - 11 - (i > 5 ? 8 : 0)
    return `<rect data-p="tok" data-dx="${sx - x}" data-dy="${sy - y}" x="${x}" y="${y}" width="28" height="18" rx="5" fill="${C.main}" fill-opacity="${0.5 + (i % 3) * 0.18}" stroke="${C.light}" stroke-opacity="0.5"/>`
  }).join('')
  return `<g data-p="sat">${panel(uid, Q.x, Q.y, Q.w, Q.h)}
    <rect x="${Q.x + 16}" y="${Q.y + 18}" width="70" height="8" rx="4" fill="${C.main}" opacity="0.5"/>
    <circle data-p="q-alert" cx="${Q.x + Q.w - 24}" cy="${Q.y + 22}" r="6" fill="${ALERT}"/>
    ${lanes}${toks}</g>`
}

function schedule(uid) {
  const { x, y, cols, rows, cell, gap } = CAL
  const hi = HI.map(([k, r, sk, sr]) => {
    const [cx, cy] = calCell(x, y, cell, gap, k, r)
    const [sx, sy] = calCell(x, y, cell, gap, sk, sr)
    return `<rect data-p="cal-hi" data-dx="${sx - cx}" data-dy="${sy - cy}" x="${cx}" y="${cy}" width="${cell}" height="${cell}" rx="4" fill="${C.main}"/>`
  }).join('')
  return `<g data-p="sat">${calendar(uid, C, x, y, cols, rows, cell, gap, 'cal')}${hi}</g>`
}

function resources(uid) {
  let cols = ''
  for (const x of COLX) cols += `<path d="${roundRect(x, RES.y + 40, 62, 104, 8)}" fill="none" stroke="${C.light}" stroke-opacity="0.18" stroke-dasharray="4 4"/>`
  const cards = COLX.map((x, i) => {
    // Start: stacked on column 0.
    const sx = COLX[0] - x + i * 5
    const sy = -i * 6
    return `<g data-p="task" data-dx="${sx}" data-dy="${sy}"><path d="${roundRect(x + 4, RES.y + 52, 54, 40, 6)}" fill="${C.main}" fill-opacity="${0.85 - i * 0.18}" stroke="${C.light}" stroke-opacity="0.6"/>
      <rect x="${x + 12}" y="${RES.y + 62}" width="30" height="5" rx="2.5" fill="${C.light}" opacity="0.85"/><rect x="${x + 12}" y="${RES.y + 74}" width="38" height="4" rx="2" fill="${C.light}" opacity="0.45"/></g>`
  }).join('')
  const dots = COLX.map((x, i) => `<circle data-p="res-dot" cx="${x + 31}" cy="${RES.y + 128}" r="6" fill="${i === 0 ? ALERT : C.light}" opacity="${i === 0 ? 1 : 0.2}"/>`).join('')
  return `<g data-p="sat">${panel(uid, RES.x, RES.y, RES.w, RES.h)}
    <rect x="${RES.x + 16}" y="${RES.y + 18}" width="80" height="8" rx="4" fill="${C.main}" opacity="0.5"/>${cols}${dots}${cards}</g>`
}

function workload(uid) {
  const bars = WL_END.map((s, i) => {
    const x = WL.x + 30 + i * 52
    return `<rect x="${x}" y="${WL.y + 40}" width="30" height="100" rx="6" fill="${C.light}" opacity="0.06"/>
      <rect data-p="wl" data-s="${WL_START[i]}" data-e="${s}" x="${x}" y="${WL.y + 40}" width="30" height="100" rx="6" fill="${WL_START[i] > 0.5 ? ALERT : C.main}"/>`
  }).join('')
  return `<g data-p="sat">${panel(uid, WL.x, WL.y, WL.w, WL.h)}
    <rect x="${WL.x + 16}" y="${WL.y + 18}" width="60" height="8" rx="4" fill="${C.main}" opacity="0.5"/>${bars}</g>`
}

function opsConsole(uid) {
  const { x, y, w, h } = CON
  let sched = ''
  for (let i = 0; i < 6; i += 1) sched += `<rect data-p="c-sched" x="${x + 26 + i * 34}" y="${y + 50}" width="26" height="16" rx="4" fill="${C.light}" opacity="0.1"/>`
  let gauges = ''
  for (let i = 0; i < 4; i += 1) {
    gauges += `<rect x="${x + 26 + i * 44}" y="${y + 96}" width="26" height="120" rx="6" fill="${C.light}" opacity="0.06"/>
      <rect data-p="cg" data-s="${WL_START[i]}" data-e="${WL_END[i]}" x="${x + 26 + i * 44}" y="${y + 96}" width="26" height="120" rx="6" fill="url(#${uid}-solid)"/>`
  }
  const rx = x + w - 84
  const ry = y + 150
  return `<g data-p="console">${panel(uid, x, y, w, h, 18)}
    <rect x="${x + 26}" y="${y + 22}" width="${w - 52}" height="10" rx="5" fill="${C.main}" opacity="0.55"/>
    ${sched}${gauges}
    <circle cx="${rx}" cy="${ry}" r="50" fill="none" stroke="${C.light}" stroke-opacity="0.12" stroke-width="10"/>
    <circle data-p="ring" cx="${rx}" cy="${ry}" r="50" fill="none" stroke="${C.main}" stroke-width="10" stroke-linecap="round" transform="rotate(-90 ${rx} ${ry})"/>
    <circle data-p="ring-core" cx="${rx}" cy="${ry}" r="18" fill="${C.light}" opacity="0.15"/>
    <circle data-p="sync" cx="${rx}" cy="${ry}" r="50" fill="none" stroke="${C.light}" stroke-width="2" opacity="0"/></g>`
}

export const AN01 = {
  id: 'AN01',
  color: C,
  duration: 8,

  markup(uid) {
    const paths = PATHS.map((d) => `<path data-p="path" d="${d}" fill="none" stroke="${C.main}" stroke-width="2.5" stroke-linecap="round" opacity="0.8" filter="url(#${uid}-glow)"/>`).join('')
    const sigs = Array.from({ length: 8 }, () => signal(uid, C, 'sig')).join('')
    return `${artDefs(uid, C)}${sceneDefs(uid)}${mgDefs(uid, C)}
    ${artFrame(uid, 1)}
    <g data-p="art" transform="${ART_T}">
      ${keyLight(uid, CON.x + CON.w / 2, CON.y + CON.h / 2, 520, 320)}
      ${paths}
      ${queue(uid)}${schedule(uid)}${resources(uid)}${workload(uid)}
      ${opsConsole(uid)}
      ${sigs}
    </g>
    <rect width="1600" height="900" fill="url(#${uid}-edge)" pointer-events="none"/>`
  },

  intro(gsap, q) {
    const tl = gsap.timeline({ paused: true, defaults: { ease: 'power2.out' } })
    const paths = q('[data-p="path"]')
    const scaleFrom = (key) => (i, el) => Number(el.dataset[key])
    tl.set(paths, { drawSVG: '0%' }, 0)
      .set(q('[data-p="ring"]'), { drawSVG: '0%' }, 0)
      .set(q('[data-p="wl"], [data-p="cg"]'), { scaleY: scaleFrom('s'), transformOrigin: '50% 100%' }, 0)
    setOffsets(tl, q('[data-p="tok"], [data-p="cal-hi"], [data-p="task"]'))
    // 0–2 s: the separate operational elements appear; one queue is overloaded.
    tl.fromTo(q('[data-p="key"]'), { opacity: 0.3 }, { opacity: 1, duration: 1.4 }, 0)
      .fromTo(q('[data-p="sat"]'), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.7, stagger: 0.25, ease: 'power3.out' }, 0.1)
      .to(q('[data-p="q-alert"]'), { opacity: 0.3, duration: 0.2, repeat: 5, yoyo: true }, 1.0)
      .set(q('[data-p="console"]'), { opacity: 0, scale: 0.7, transformOrigin: '50% 50%' }, 0)
      // 2–4 s: the console assembles and blue pathways connect everything.
      .to(q('[data-p="console"]'), { opacity: 1, scale: 1, duration: 0.8, ease: 'back.out(1.4)' }, 2.0)
      .to(paths, { drawSVG: '0% 100%', duration: 0.8, stagger: 0.1, ease: 'power2.inOut' }, 2.3)
    travel(tl, q('[data-p="sig"]'), paths, 2.9, 0.7, 0.12)
    // 4–6 s: requests organise into lanes, tasks spread, calendars synchronise,
    // workloads balance.
    tl.to(q('[data-p="tok"]'), { x: 0, y: 0, duration: 0.8, stagger: 0.05, ease: 'power3.inOut' }, 4.0)
      .to(q('[data-p="q-alert"]'), { fill: C.light, opacity: 0.6, duration: 0.4 }, 4.5)
      .to(q('[data-p="task"]'), { x: 0, y: 0, duration: 0.7, stagger: 0.15, ease: 'power3.inOut' }, 4.2)
      .to(q('[data-p="res-dot"]'), { fill: C.main, opacity: 1, duration: 0.3, stagger: 0.15 }, 4.6)
      .to(q('[data-p="cal-hi"]'), { x: 0, y: 0, duration: 0.7, stagger: 0.1, ease: 'power3.inOut' }, 4.3)
      .to(q('[data-p="c-sched"]'), { opacity: 0.8, fill: C.main, duration: 0.25, stagger: 0.08 }, 4.6)
      .to(q('[data-p="wl"]'), { scaleY: scaleFrom('e'), fill: C.main, duration: 0.9, ease: 'power3.inOut' }, 4.6)
      .to(q('[data-p="cg"]'), { scaleY: scaleFrom('e'), duration: 0.9, ease: 'power3.inOut' }, 4.7)
      // 6–8 s: the whole synchronised operation is visible.
      .to(q('[data-p="ring"]'), { drawSVG: '0% 100%', duration: 1.0, ease: 'power2.inOut' }, 5.9)
      .to(q('[data-p="ring-core"]'), { opacity: 0.6, duration: 0.4 }, 6.7)
      .fromTo(q('[data-p="sync"]'), { opacity: 0.9, scale: 1, transformOrigin: '50% 50%' }, { opacity: 0, scale: 2.2, duration: 0.9, immediateRender: false }, 6.8)
      .to(paths, { opacity: 1, duration: 0.5 }, 6.8)
    travel(tl, q('[data-p="sig"]').slice(0, 4), paths, 6.9, 0.8, 0.05)
    return hold(tl)
  },

  // Ambient: tasks progress, calendar highlights pulse, workloads breathe and
  // signals keep travelling to the console.
  idle(gsap, q) {
    const tl = gsap.timeline({ paused: true, repeat: -1, defaults: { ease: 'sine.inOut' } })
    tl.fromTo(q('[data-p="tok"]'), { x: 0 }, { x: 5, duration: 1, stagger: 0.12, yoyo: true, repeat: 1 }, 0)
      .fromTo(q('[data-p="cal-hi"]'), { opacity: 1 }, { opacity: 0.45, duration: 0.9, stagger: 0.4, yoyo: true, repeat: 1 }, 0)
      .fromTo(q('[data-p="wl"]'), { scaleY: (i, el) => Number(el.dataset.e) }, { scaleY: (i, el) => Number(el.dataset.e) + 0.08, duration: 1.4, stagger: 0.2, yoyo: true, repeat: 1, transformOrigin: '50% 100%' }, 0)
      .fromTo(q('[data-p="key"]'), { opacity: 1 }, { opacity: 0.75, duration: 2, yoyo: true, repeat: 1 }, 0)
    travel(tl, q('[data-p="sig"]').slice(0, 4), q('[data-p="path"]'), 0.2, 1.1, 0.8)
    return tl
  },

  bridge: {
    in: roundRect(CAL.x, CAL.y, ...calSize(CAL.cols, CAL.rows, CAL.cell, CAL.gap), 14), // the schedule (from AN05's academic calendar)
    out: roundRect(COLX[0] + 4, RES.y + 52, 54, 40, 6), // a task card (to AN02's invitation)
  },

  miniature: `<rect x="12" y="16" width="40" height="34" rx="6" fill="currentColor" fill-opacity="0.18" stroke="currentColor" stroke-width="2"/>
    <rect x="12" y="16" width="40" height="8" rx="4" fill="currentColor" fill-opacity="0.6"/>
    <rect x="17" y="29" width="8" height="6" rx="2" fill="currentColor"/><rect x="28" y="29" width="8" height="6" rx="2" fill="currentColor" fill-opacity="0.4"/><rect x="39" y="38" width="8" height="6" rx="2" fill="currentColor"/>`,
}
