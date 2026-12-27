// P04-C05 · AI Product Capabilities (LCG05). The network AI05 builds, the
// five miniatures gather around it, the network turns from eSchoolPROS gold
// back to MindPROS blue, small pulses travel inward, then the four capability
// illustrations reveal under stable live labels. Run inside useSectionMotion.
import { streak } from '../../art/scene'
import { BLUE, SLOTS } from './art'

const CX = 400
const CY = 260

function travel(tl, dot, path, at, dur) {
  tl.set(dot, { opacity: 1, immediateRender: false }, at)
    .to(dot, { motionPath: { path, align: path, alignOrigin: [0.5, 0.5] }, duration: dur, ease: 'power1.in' }, at)
    .to(dot, { opacity: 0, duration: 0.15 }, at + dur - 0.1)
  streak(tl, dot, at, dur)
}

function ai01(gsap, q, tl, idle, at) {
  const docs = q('[data-p="doc"]')
  tl.from(q('[data-p="vault"]'), { opacity: 0, scale: 0.9, transformOrigin: '50% 50%', duration: 0.7, ease: 'power2.out' }, at)
    .from(docs, { opacity: 0, x: -20, duration: 0.4, stagger: 0.08 }, at + 0.2)
    .to(docs, { x: (i, el) => Number(el.dataset.dx), scale: 0.5, transformOrigin: '50% 50%', opacity: 0, duration: 0.6, ease: 'power2.in', stagger: 0.18 }, at + 0.7)
    .from(q('[data-p="fill-lines"] rect'), { scaleX: 0, transformOrigin: '0% 50%', duration: 0.4, stagger: 0.18 }, at + 1.1)
    .from(q('[data-p="badge"]'), { scale: 0, transformOrigin: '50% 50%', duration: 0.4, ease: 'back.out(2)' }, at + 1.7)
    .from(q('[data-p="tick"]'), { drawSVG: 0, duration: 0.3 }, at + 1.9)
  const loop = gsap.timeline({ repeat: -1, repeatDelay: 1.6 })
  loop.fromTo(docs, { x: 0, scale: 1, opacity: 0 }, { opacity: 1, duration: 0.3, stagger: 0.1, immediateRender: false }, 0)
    .to(docs, { x: (i, el) => Number(el.dataset.dx), scale: 0.5, opacity: 0, duration: 0.6, ease: 'power2.in', stagger: 0.18 }, 0.6)
    .to(q('[data-p="badge"]'), { scale: 1.12, transformOrigin: '50% 50%', duration: 0.25, yoyo: true, repeat: 1 }, 1.4)
  idle.add(loop, 0.3)
}

function ai02(gsap, q, tl, idle, at) {
  tl.from(q('[data-p="piece"]'), {
    x: (i, el) => Number(el.dataset.dx || 0),
    y: (i, el) => Number(el.dataset.dy || 0),
    opacity: 0,
    duration: 0.6,
    ease: 'power3.out',
    stagger: 0.12,
  }, at)
    .from(q('[data-p="link"]'), { drawSVG: 0, duration: 0.5, ease: 'power2.inOut', stagger: 0.12 }, at + 0.6)
  const [l0, l1, l2] = q('[data-p="link"]')
  const dot = q('[data-p="pulse"]')[0]
  const loop = gsap.timeline({ repeat: -1, repeatDelay: 0.8 })
  travel(loop, dot, l0, 0, 0.5)
  travel(loop, dot, l1, 0.6, 0.6)
  travel(loop, dot, l0, 1.7, 0.5)
  travel(loop, dot, l2, 2.3, 0.6)
  idle.add(loop, 0.6)
}

function ai03(gsap, q, tl, idle, at) {
  tl.from(q('[data-p="axis"]'), { drawSVG: 0, duration: 0.5 }, at)
    .from(q('[data-p="dot"]'), {
      x: (i, el) => Number(el.dataset.sx),
      y: (i, el) => Number(el.dataset.sy),
      opacity: 0,
      duration: 0.8,
      ease: 'power3.inOut',
      stagger: 0.06,
    }, at + 0.1)
    .from(q('[data-p="bar"]'), { scaleY: 0, transformOrigin: '50% 100%', duration: 0.55, ease: 'power2.out', stagger: 0.07 }, at + 0.9)
    .from(q('[data-p="trend"]'), { drawSVG: 0, duration: 0.7, ease: 'power2.inOut' }, at + 1.4)
  idle.to(q('[data-p="dot"]'), {
    scale: 1.5,
    transformOrigin: '50% 50%',
    duration: 0.3,
    ease: 'sine.inOut',
    stagger: { each: 0.15, repeat: -1, yoyo: true, repeatDelay: 2.2 },
  }, 0)
}

function ai04(gsap, q, tl, idle, at) {
  const token = q('[data-p="token"]')
  tl.from(q('[data-p="flow"]'), { drawSVG: 0, duration: 0.5 }, at)
    .from(q('[data-p="gate"]'), { scale: 0.6, opacity: 0, transformOrigin: '50% 50%', duration: 0.45, ease: 'back.out(1.8)' }, at + 0.3)
    .from(token, { opacity: 0, duration: 0.2 }, at + 0.5)
    .to(token, { x: 70, duration: 0.6, ease: 'power2.out' }, at + 0.6)
    .from(q('[data-p="lens"]'), { opacity: 0, y: 10, duration: 0.4 }, at + 1.0)
    .fromTo(q('[data-p="iris"]'), { x: -14 }, { x: 14, duration: 0.5, yoyo: true, repeat: 1, ease: 'sine.inOut' }, at + 1.2)
    .from(q('[data-p="stamp"]'), { scale: 0, transformOrigin: '50% 50%', duration: 0.4, ease: 'back.out(2.2)' }, at + 2.2)
    .from(q('[data-p="tick"]'), { drawSVG: 0, duration: 0.3 }, at + 2.4)
    .to(q('[data-p="bar-gate"]'), { opacity: 0, duration: 0.2 }, at + 2.2)
    .from(q('[data-p="flow-out"]'), { drawSVG: 0, duration: 0.5 }, at + 2.5)
    .to(token, { x: 240, duration: 0.7, ease: 'power2.in' }, at + 2.5)
    .to(token, { opacity: 0, duration: 0.2 }, at + 3.0)
  const loop = gsap.timeline({ repeat: -1, repeatDelay: 1.2 })
  loop.fromTo(token, { x: 0, opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, 0)
    .to(token, { x: 70, duration: 0.6, ease: 'power2.out' }, 0.1)
    .fromTo(q('[data-p="stamp"]'), { scale: 1 }, { scale: 0.9, transformOrigin: '50% 50%', duration: 0.2, immediateRender: false }, 0.3)
    .to(q('[data-p="iris"]'), { x: 14, duration: 0.5, ease: 'sine.inOut' }, 0.7)
    .to(q('[data-p="iris"]'), { x: -14, duration: 0.5, ease: 'sine.inOut' }, 1.2)
    .to(q('[data-p="stamp"]'), { scale: 1.1, duration: 0.2, ease: 'back.out(3)' }, 1.7)
    .to(q('[data-p="stamp"]'), { scale: 1, duration: 0.2 }, 1.9)
    .to(token, { x: 240, duration: 0.7, ease: 'power2.in' }, 1.9)
    .to(token, { opacity: 0, duration: 0.2 }, 2.4)
  idle.add(loop, 0.9)
}

const CARDS = [ai01, ai02, ai03, ai04]

// Only the four capability drawings (the network above them is a rendered film,
// SectionFilm). root: the row of capabilities. Plays once when it comes on screen.
export function buildCards({ gsap, root, reducedMotion }) {
  if (reducedMotion) return {}
  const q = gsap.utils.selector(root)
  const cards = q('[data-cap]')
  const intro = gsap.timeline({ paused: true })
  const idle = gsap.timeline({ paused: true })
  intro.from(cards.map((c) => c.querySelector('svg')), { opacity: 0, y: 30, duration: 0.7, ease: 'power3.out', stagger: 0.15 }, 0)
  const cardIdle = gsap.timeline()
  cards.forEach((card, i) => CARDS[i](gsap, gsap.utils.selector(card), intro, cardIdle, 0.2 + i * 0.25))
  idle.add(cardIdle, 0)
  return { intro, idle }
}

export function buildMotion({ gsap, root, reducedMotion }) {
  const q = gsap.utils.selector(root)
  const net = q('[data-p="net"]')
  const dots = q('[data-p="dots"]')
  if (reducedMotion) {
    gsap.set(net, { attr: { stroke: BLUE.main } })
    gsap.set(dots, { attr: { fill: BLUE.main } })
    return {}
  }
  const minis = q('[data-p="mini"]')
  const spokes = q('[data-p="spoke"]')
  const pulses = q('[data-p="pulse"]').filter((p) => p.closest('[data-network]'))
  const intro = gsap.timeline({ paused: true })
  const idle = gsap.timeline({ paused: true })

  // The copy reveals come from parallax.js; this builds the drawings.
  intro
    .from(q('[data-p="core"]'), { scale: 0, svgOrigin: `${CX} ${CY}`, duration: 0.9, ease: 'power3.out' }, 0.1)
    .from(q('[data-p="core-dot"]'), { scale: 0, svgOrigin: `${CX} ${CY}`, duration: 0.5, ease: 'back.out(2)' }, 0.3)
    .from(q('[data-p="ring"]'), { opacity: 0, scale: 0.8, svgOrigin: `${CX} ${CY}`, duration: 0.9, stagger: 0.15 }, 0.3)
    .from(q('[data-p="edge"]'), { drawSVG: 0, duration: 0.5, ease: 'power1.out', stagger: 0.025 }, 0.4)
    .from(q('[data-p="node"]'), { scale: 0, transformOrigin: '50% 50%', duration: 0.3, stagger: 0.03 }, 0.7)
    .from(minis, {
      x: (i) => (SLOTS[i][0] - CX) * 0.5,
      y: (i) => (SLOTS[i][1] - CY) * 0.5,
      opacity: 0,
      duration: 1.0,
      ease: 'power3.out',
      stagger: 0.1,
    }, 0.9)
    .from(spokes, { drawSVG: 0, duration: 0.6, ease: 'power2.inOut', stagger: 0.08 }, 1.5)
    .to(net, { attr: { stroke: BLUE.main }, duration: 1.0, ease: 'sine.inOut' }, 1.8)
    .to(dots, { attr: { fill: BLUE.main }, duration: 1.0, ease: 'sine.inOut' }, 1.8)
  pulses.forEach((p, i) => travel(intro, p, spokes[i], 2.6 + i * 0.08, 0.7))
  intro.to(q('[data-p="core"]'), { scale: 1.15, svgOrigin: `${CX} ${CY}`, duration: 0.25, yoyo: true, repeat: 1 }, 3.2)

  // The columns themselves move with the parallax; animate their drawings only.
  const cards = q('[data-cap]')
  intro.from(cards.map((c) => c.querySelector('svg')), { opacity: 0, y: 30, duration: 0.7, ease: 'power3.out', stagger: 0.15 }, 3.0)
  const cardIdle = gsap.timeline()
  cards.forEach((card, i) => CARDS[i](gsap, gsap.utils.selector(card), intro, cardIdle, 3.2 + i * 0.25))
  idle.add(cardIdle, 0)

  // Network idle: pulses keep travelling inward, the core breathes, the
  // miniatures drift a little.
  const pulseLoop = gsap.timeline({ repeat: -1, repeatDelay: 0.6 })
  pulses.forEach((p, i) => travel(pulseLoop, p, spokes[i], i * 0.45, 0.9))
  idle.add(pulseLoop, 0)
    .to(q('[data-p="core"]'), { scale: 1.1, svgOrigin: `${CX} ${CY}`, duration: 2.2, ease: 'sine.inOut', repeat: -1, yoyo: true }, 0)
  minis.forEach((m, i) => idle.to(m, { y: i % 2 ? 5 : -5, duration: 2.4 + i * 0.3, ease: 'sine.inOut', repeat: -1, yoyo: true }, 0))
  return { intro, idle }
}
