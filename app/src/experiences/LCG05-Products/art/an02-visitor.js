// AN02 · visitorPROS · violet. Owner story (2026-12-23): "Seamless Visitor
// Management". 0–2 s a digital invitation arrives on a smartphone; registration
// elements assemble and become a visitor pass with an abstract QR pattern.
// 2–4 s a reception kiosk emerges, a scanning line crosses the pass and the
// check-in is confirmed. 4–6 s the access gate opens while a host notification
// appears on another device. 6–8 s the view widens to an abstract floor plan
// connecting phone, kiosk, gate and host device.
// Primary object: smartphone and kiosk. Motion: registration and confirmation.
import { ART_T, artDefs, artFrame, roundRect, smoothPath } from './common'
import { device, hold, keyLight, lines, mgDefs, panel, qr, sceneDefs, tick } from './scene'

const C = { main: '#A879FF', light: '#E3D4FF', deep: '#1A1640' }
const ALERT = '#FF7A6B'
const PH = { x: 380, y: 240, w: 150, h: 300 }
const PASS = { x: 402, y: 286, w: 106, h: 200 }
const QR = { x: 420, y: 330, n: 7, m: 10 }
const KIOSK = { x: 640, y: 250, w: 150, h: 180 }
const KC = [KIOSK.x + KIOSK.w / 2, KIOSK.y + 77] // centre of the kiosk screen
const GATE = { l: 880, r: 1020, top: 470, bottom: 620 }
const HOST = { x: 1130, y: 280, w: 180, h: 116 }
// The floor plan is drawn for the widened view (devices scaled 0.86 about the centre).
const S = 0.86
const sc = ([x, y]) => [Math.round(800 + (x - 800) * S), Math.round(450 + (y - 450) * S)]
const NODES = [[455, 560], [715, 640], [950, 560], [1220, 420]].map(sc)
const PLAN = [
  roundRect(290, 176, 1020, 560, 20),
  'M610 176V330', 'M610 560V736', 'M830 176V300', 'M830 640V736', 'M1040 176V300', 'M1040 470H1310',
]
const MON = [[330, 214], [650, 214], [1270, 214], [330, 700], [870, 700], [1270, 700]]

function phone(uid) {
  const fields = [0, 1, 2].map((i) => `<g data-p="field"><path d="${roundRect(PASS.x, 300 + i * 40, PASS.w, 26, 7)}" fill="${C.light}" fill-opacity="0.1" stroke="${C.light}" stroke-opacity="0.4"/>
    <rect x="${PASS.x + 10}" y="${310 + i * 40}" width="${[56, 70, 44][i]}" height="6" rx="3" fill="${C.light}" opacity="0.6"/></g>`).join('')
  return `<g data-p="phone">
    ${device(uid, roundRect(PH.x, PH.y, PH.w, PH.h, 26))}
    <path d="${roundRect(PH.x + 10, PH.y + 14, PH.w - 20, PH.h - 28, 18)}" fill="#090E26"/>
    <rect x="${PH.x + PH.w / 2 - 18}" y="${PH.y + 20}" width="36" height="6" rx="3" fill="#1E2A55"/>
    ${fields}
    <g data-p="pass">
      <rect data-p="pass-glow" x="${PASS.x - 8}" y="${PASS.y - 8}" width="${PASS.w + 16}" height="${PASS.h + 16}" rx="16" fill="${C.main}" opacity="0.2" filter="url(#${uid}-blur12)"/>
      <path data-p="pass-rim" d="${roundRect(PASS.x, PASS.y, PASS.w, PASS.h, 10)}" fill="#F4F0FF" stroke="${C.main}" stroke-width="2"/>
      <path d="M${PASS.x} ${PASS.y + 10}Q${PASS.x} ${PASS.y} ${PASS.x + 10} ${PASS.y}H${PASS.x + PASS.w - 10}Q${PASS.x + PASS.w} ${PASS.y} ${PASS.x + PASS.w} ${PASS.y + 10}V${PASS.y + 28}H${PASS.x}Z" fill="${C.main}"/>
      ${qr(QR.x, QR.y, QR.n, QR.m, 2402, '#2A1F5C')}
      ${lines(PASS.x + 18, 420, [70, 52], C.main, 14)}
    </g>
    <g data-p="scanner"><rect x="${PASS.x - 10}" y="${QR.y - 5}" width="${PASS.w + 20}" height="10" fill="url(#${uid}-beam)" opacity="0.6" filter="url(#${uid}-glow)"/>
      <path d="M${PASS.x - 6} ${QR.y}H${PASS.x + PASS.w + 6}" stroke="${C.light}" stroke-width="2.5" stroke-linecap="round"/></g>
  </g>`
}

function invitation(uid) {
  const [cx, cy] = [PH.x + PH.w / 2, 390]
  return `<g data-p="invite"><rect x="${cx - 40}" y="${cy - 28}" width="80" height="56" rx="8" fill="${C.light}" filter="url(#${uid}-glow)"/>
    <path d="M${cx - 38} ${cy - 24}L${cx} ${cy + 4}L${cx + 38} ${cy - 24}" fill="none" stroke="${C.main}" stroke-width="3" stroke-linejoin="round"/></g>`
}

function kiosk(uid) {
  const { x, y, w, h } = KIOSK
  return `<g data-p="kiosk">
    <path data-p="kbeam" d="M${x + 22} ${y + 161}L${PASS.x + PASS.w + 4} ${QR.y - 20}L${PASS.x + PASS.w + 4} ${QR.y + 90}Z" fill="${C.light}" opacity="0"/>
    <rect x="${x + w / 2 - 12}" y="${y + h}" width="24" height="190" fill="url(#${uid}-device)"/>
    <path d="${roundRect(x + w / 2 - 60, y + h + 186, 120, 12, 6)}" fill="url(#${uid}-device)" stroke="url(#${uid}-rim)"/>
    ${device(uid, roundRect(x, y, w, h, 18))}
    <path d="${roundRect(x + 12, y + 12, w - 24, 130, 10)}" fill="#090E26"/>
    <path data-p="kscreen" d="${roundRect(x + 12, y + 12, w - 24, 130, 10)}" fill="url(#${uid}-screen)" opacity="0.12"/>
    <path data-p="kpad" d="${roundRect(x + 22, y + 154, w - 44, 14, 6)}" fill="${C.light}" opacity="0.3"/>
    <circle data-p="kring" cx="${KC[0]}" cy="${KC[1]}" r="30" fill="none" stroke="${C.light}" stroke-width="3" opacity="0"/>
    <path data-p="ktick" d="${tick(KC[0], KC[1], 1.5)}" fill="none" stroke="#F4F0FF" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
  </g>`
}

function gate(uid) {
  const { l, r, top, bottom } = GATE
  const mid = (l + 26 + r) / 2
  return `<g data-p="gate">
    <ellipse cx="${(l + r + 26) / 2}" cy="${bottom + 2}" rx="110" ry="8" fill="#000" opacity="0.4" filter="url(#${uid}-soft)"/>
    <path data-p="flapL" d="${roundRect(l + 26, top + 34, mid - l - 26, 56, 6)}" fill="${C.light}" fill-opacity="0.18" stroke="${C.light}" stroke-opacity="0.7" stroke-width="2"/>
    <path data-p="flapR" d="${roundRect(mid, top + 34, r - mid, 56, 6)}" fill="${C.light}" fill-opacity="0.18" stroke="${C.light}" stroke-opacity="0.7" stroke-width="2"/>
    <path d="${roundRect(l, top, 26, bottom - top, 8)}" fill="url(#${uid}-device)" stroke="url(#${uid}-rim)" stroke-width="1.5"/>
    <path d="${roundRect(r, top, 26, bottom - top, 8)}" fill="url(#${uid}-device)" stroke="url(#${uid}-rim)" stroke-width="1.5"/>
    <rect data-p="gled" x="${l + 6}" y="${top + 10}" width="14" height="5" rx="2.5" fill="${ALERT}"/>
    <rect data-p="gled" x="${r + 6}" y="${top + 10}" width="14" height="5" rx="2.5" fill="${ALERT}"/>
  </g>`
}

function host(uid) {
  const { x, y, w, h } = HOST
  const [bx, by] = [x + 92, y + 42]
  return `<g data-p="host">
    ${device(uid, roundRect(x, y, w, h, 10))}
    <path d="${roundRect(x + 10, y + 10, w - 20, h - 20, 6)}" fill="#090E26"/>
    <path data-p="hscreen" d="${roundRect(x + 10, y + 10, w - 20, h - 20, 6)}" fill="url(#${uid}-screen)" opacity="0.1"/>
    <path d="M${x - 18} ${y + h}H${x + w + 18}L${x + w + 2} ${y + h + 14}H${x - 2}Z" fill="url(#${uid}-device)" stroke="url(#${uid}-rim)"/>
    <g data-p="hnote"><path d="${roundRect(x + 60, y + 22, 100, 42, 8)}" fill="${C.main}"/>
      <path data-p="bell" d="M${bx - 12} ${by + 6}C${bx - 12} ${by - 12} ${bx} ${by - 14} ${bx} ${by - 14}C${bx} ${by - 14} ${bx + 12} ${by - 12} ${bx + 12} ${by + 6}Z M${bx - 3} ${by + 9}H${bx + 3}" fill="#F4F0FF" stroke="#F4F0FF" stroke-width="2"/>
      ${lines(x + 116, y + 34, [34, 24], '#F4F0FF', 12)}</g>
    <circle data-p="hring" cx="${bx}" cy="${by}" r="30" fill="none" stroke="${C.light}" stroke-width="2.5" opacity="0"/>
  </g>`
}

export const AN02 = {
  id: 'AN02',
  color: C,
  duration: 8,

  markup(uid) {
    const plan = PLAN.map((d) => `<path data-p="plan" d="${d}" fill="none" stroke="${C.light}" stroke-opacity="0.35" stroke-width="2" stroke-linecap="round"/>`).join('')
    const route = smoothPath(NODES)
    const nodes = NODES.map(([x, y]) => `<g data-p="node"><circle cx="${x}" cy="${y}" r="14" fill="${C.main}" opacity="0.25"/><circle cx="${x}" cy="${y}" r="6" fill="${C.light}"/></g>`).join('')
    const mon = MON.map(([x, y]) => `<circle data-p="mon" cx="${x}" cy="${y}" r="4" fill="${C.light}" opacity="0"/>`).join('')
    return `${artDefs(uid, C)}${sceneDefs(uid)}${mgDefs(uid, C)}
    ${artFrame(uid, 2)}
    <g data-p="art" transform="${ART_T}">
      ${keyLight(uid, 600, 400, 460, 300)}
      <g data-p="planset">${panel(uid, 290, 176, 1020, 560, 20, 'data-p="plan-bg" opacity="0"')}${plan}${mon}
        <path data-p="route" d="${route}" fill="none" stroke="${C.main}" stroke-width="3" stroke-dasharray="2 10" stroke-linecap="round"/>${nodes}</g>
      <g data-p="devices">${gate(uid)}${host(uid)}${kiosk(uid)}${phone(uid)}${invitation(uid)}</g>
    </g>
    <rect width="1600" height="900" fill="url(#${uid}-edge)" pointer-events="none"/>`
  },

  intro(gsap, q) {
    const tl = gsap.timeline({ paused: true, defaults: { ease: 'power2.out' } })
    tl.set(q('[data-p="plan"], [data-p="route"], [data-p="ktick"]'), { drawSVG: '0%' }, 0)
      .set(q('[data-p="node"]'), { opacity: 0, scale: 0.3, transformOrigin: '50% 50%' }, 0)
      .set(q('[data-p="pass"], [data-p="scanner"]'), { opacity: 0 }, 0)
      .set(q('[data-p="kiosk"]'), { opacity: 0, x: 60 }, 0)
      .set(q('[data-p="gate"], [data-p="host"]'), { opacity: 0 }, 0)
      .set(q('[data-p="hnote"]'), { opacity: 0, x: 30 }, 0)
      .set(q('[data-p="field"]'), { opacity: 0, x: -30 }, 0)
      // 0–2 s: the invitation arrives; registration assembles into a pass.
      .fromTo(q('[data-p="key"]'), { opacity: 0.3 }, { opacity: 1, duration: 1.2 }, 0)
      .fromTo(q('[data-p="phone"]'), { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.6, ease: 'power3.out' }, 0.05)
      .fromTo(q('[data-p="invite"]'), { opacity: 0, y: -170, scale: 0.8, transformOrigin: '50% 50%' }, { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: 'power3.out', immediateRender: true }, 0.35)
      .to(q('[data-p="invite"]'), { scale: 0.5, opacity: 0, duration: 0.3 }, 1.0)
      .to(q('[data-p="field"]'), { opacity: 1, x: 0, duration: 0.3, stagger: 0.1 }, 1.05)
      .to(q('[data-p="field"]'), { opacity: 0, scale: 0.92, transformOrigin: '50% 50%', duration: 0.25 }, 1.6)
      .fromTo(q('[data-p="pass"]'), { opacity: 0, scale: 0.85, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: 0.45, ease: 'back.out(1.6)', immediateRender: false }, 1.65)
      // 2–4 s: the kiosk emerges, scans the pass and confirms check-in.
      .to(q('[data-p="kiosk"]'), { opacity: 1, x: 0, duration: 0.6, ease: 'power3.out' }, 2.0)
      .to(q('[data-p="kbeam"]'), { opacity: 0.1, duration: 0.3 }, 2.5)
      .to(q('[data-p="kpad"]'), { opacity: 1, duration: 0.2 }, 2.5)
      .to(q('[data-p="scanner"]'), { opacity: 1, duration: 0.15 }, 2.5)
      .fromTo(q('[data-p="scanner"]'), { y: 0 }, { y: QR.n * QR.m, duration: 0.45, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, 2.55)
      .to(q('[data-p="scanner"], [data-p="kbeam"]'), { opacity: 0, duration: 0.2 }, 3.45)
      .to(q('[data-p="kscreen"]'), { opacity: 1, duration: 0.3 }, 3.4)
      .fromTo(q('[data-p="kring"]'), { opacity: 0.9, scale: 0.6, transformOrigin: '50% 50%' }, { opacity: 0, scale: 1.6, duration: 0.7, immediateRender: false }, 3.45)
      .to(q('[data-p="ktick"]'), { drawSVG: '0% 100%', duration: 0.35, ease: 'power2.inOut' }, 3.5)
      .to(q('[data-p="pass-glow"]'), { opacity: 0.6, duration: 0.3 }, 3.5)
      // 4–6 s: the gate opens while the host is notified.
      .to(q('[data-p="gate"], [data-p="host"]'), { opacity: 1, duration: 0.4, stagger: 0.1 }, 3.7)
      .to(q('[data-p="gled"]'), { fill: C.light, duration: 0.2 }, 4.2)
      .to(q('[data-p="flapL"]'), { scaleX: 0.08, transformOrigin: '0% 50%', duration: 0.7, ease: 'power2.inOut' }, 4.3)
      .to(q('[data-p="flapR"]'), { scaleX: 0.08, transformOrigin: '100% 50%', duration: 0.7, ease: 'power2.inOut' }, 4.3)
      .to(q('[data-p="hscreen"]'), { opacity: 0.6, duration: 0.3 }, 4.3)
      .to(q('[data-p="hnote"]'), { opacity: 1, x: 0, duration: 0.4, ease: 'back.out(1.6)' }, 4.35)
      .fromTo(q('[data-p="bell"]'), { rotation: -14, transformOrigin: '50% 0%' }, { rotation: 14, duration: 0.08, repeat: 5, yoyo: true, immediateRender: false }, 4.7)
      .fromTo(q('[data-p="hring"]'), { opacity: 0.9, scale: 0.7, transformOrigin: '50% 50%' }, { opacity: 0, scale: 2, duration: 0.8, immediateRender: false }, 4.6)
      // 6–8 s: the view widens to the facility floor plan connecting every device.
      .to(q('[data-p="devices"]'), { scale: S, svgOrigin: '800 450', duration: 1.0, ease: 'power2.inOut' }, 5.9)
      .to(q('[data-p="plan-bg"]'), { opacity: 0.5, duration: 0.8 }, 6.0)
      .to(q('[data-p="plan"]'), { drawSVG: '0% 100%', duration: 0.9, stagger: 0.05, ease: 'power2.inOut' }, 6.0)
      .to(q('[data-p="route"]'), { drawSVG: '0% 100%', duration: 0.8, ease: 'power1.inOut' }, 6.6)
      .to(q('[data-p="node"]'), { opacity: 1, scale: 1, duration: 0.35, stagger: 0.12, ease: 'back.out(2)' }, 6.7)
      .to(q('[data-p="mon"]'), { opacity: 0.8, duration: 0.3, stagger: 0.06 }, 7.1)
    return hold(tl)
  },

  // Ambient: the pass glows softly, the confirmation breathes, facility
  // monitors blink and a notification signal pulses at the host.
  idle(gsap, q) {
    const tl = gsap.timeline({ paused: true, repeat: -1, defaults: { ease: 'sine.inOut' } })
    tl.fromTo(q('[data-p="pass-glow"]'), { opacity: 0.6 }, { opacity: 0.3, duration: 1.5, yoyo: true, repeat: 1 }, 0)
      .fromTo(q('[data-p="kscreen"]'), { opacity: 1 }, { opacity: 0.7, duration: 1.5, yoyo: true, repeat: 1 }, 0)
      .fromTo(q('[data-p="mon"]'), { opacity: 0.8 }, { opacity: 0.2, duration: 0.5, stagger: 0.25, yoyo: true, repeat: 1 }, 0)
      .fromTo(q('[data-p="hring"]'), { opacity: 0.6, scale: 0.7, transformOrigin: '50% 50%' }, { opacity: 0, scale: 1.8, duration: 1.2 }, 1.2)
      .fromTo(q('[data-p="key"]'), { opacity: 1 }, { opacity: 0.75, duration: 1.5, yoyo: true, repeat: 1 }, 0)
    return tl
  },

  bridge: {
    in: roundRect(PASS.x, PASS.y, PASS.w, PASS.h, 10), // the invitation and visitor pass (from AN01's task card)
    out: `M${PASS.x - 6} ${QR.y + 35}H${PASS.x + PASS.w + 6}`, // the QR scanning line (to AN03's ECG waveform)
  },

  miniature: `<rect x="22" y="14" width="20" height="36" rx="5" fill="currentColor" fill-opacity="0.25" stroke="currentColor" stroke-width="2"/>
    <rect x="27" y="21" width="4" height="4" rx="1" fill="currentColor"/><rect x="33" y="21" width="4" height="4" rx="1" fill="currentColor"/><rect x="27" y="27" width="4" height="4" rx="1" fill="currentColor"/>
    <path d="M27 41l3 3 7-7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
    <rect x="10" y="10" width="4" height="44" rx="2" fill="currentColor" fill-opacity="0.6"/><rect x="50" y="10" width="4" height="44" rx="2" fill="currentColor" fill-opacity="0.6"/>`,
}
