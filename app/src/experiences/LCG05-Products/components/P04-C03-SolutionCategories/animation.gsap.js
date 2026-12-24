// P04-C03 · Solution Categories (LCG05). Each row's illustration builds once,
// scrubbed by the scroll. Each then has a quiet loop that runs only while its
// row is on screen (Interactions.jsx plays and pauses motion.current.idles[i]).
import { streak } from '../../art/scene'

const DRAW = { duration: 0.8, ease: 'power2.inOut' }

function flow(gsap, tl, pulses, links, at, dur = 0.7) {
  pulses.forEach((p, i) => {
    const path = links[i]
    if (!path) return
    tl.set(p, { opacity: 1, immediateRender: false }, at[i])
      .to(p, { motionPath: { path, align: path, alignOrigin: [0.5, 0.5] }, duration: dur, ease: 'power1.inOut' }, at[i])
      .to(p, { opacity: 0, duration: 0.15 }, at[i] + dur - 0.1)
    streak(tl, p, at[i], dur)
  })
}

function sol01(gsap, q, tl, at) {
  const fly = q('[data-p="fly"]')
  tl.from(q('[data-p="doc"]'), { opacity: 0, y: 14, duration: 0.5, ease: 'power2.out' }, at)
    .from(fly, { opacity: 0, duration: 0.01 }, at)
    .to(fly, {
      x: (i, el) => Number(el.dataset.dx),
      y: (i, el) => Number(el.dataset.dy),
      scaleX: 0.15,
      transformOrigin: '50% 50%',
      opacity: 0,
      duration: 0.7,
      ease: 'power2.in',
      stagger: 0.08,
    }, at + 0.6)
    .from(q('[data-p="node"]'), { scale: 0, transformOrigin: '50% 50%', duration: 0.45, ease: 'back.out(2)', stagger: 0.1 }, at + 1.0)
    .from(q('[data-p="link"]'), { drawSVG: 0, ...DRAW, stagger: 0.1 }, at + 1.3)
    .from(q('[data-p="seal"]'), { opacity: 0, duration: 0.3 }, at + 1.85)
    .from(q('[data-p="seal-ring"]'), { drawSVG: 0, duration: 0.6, ease: 'power2.out' }, at + 1.9)
    .from(q('[data-p="seal-glow"]'), { opacity: 0, duration: 0.6 }, at + 2.1)
    .from(q('[data-p="check"]'), { drawSVG: 0, duration: 0.4, ease: 'power2.out' }, at + 2.3)

  const idle = gsap.timeline({ paused: true, repeat: -1, repeatDelay: 0.4 })
  flow(gsap, idle, q('[data-p="pulse"]'), q('[data-p="link"]'), [0, 0.1, 0.7, 0.8, 1.4])
  idle.to(q('[data-p="core"]'), { scale: 1.5, transformOrigin: '50% 50%', duration: 0.35, yoyo: true, repeat: 1, stagger: 0.25 }, 0.5)
    .to(q('[data-p="seal-glow"]'), { scale: 1.15, transformOrigin: '50% 50%', duration: 0.4, yoyo: true, repeat: 1 }, 2.0)
  return idle
}

function sol02(gsap, q, tl, at) {
  tl.from(q('[data-p="grid"]'), { opacity: 0, duration: 0.6 }, at)
    // Dashed guides cannot use DrawSVG (it replaces the dash pattern).
    .from(q('[data-p="guide"]'), { opacity: 0, strokeDashoffset: 45, duration: 0.8, ease: 'power1.out', stagger: 0.12 }, at + 0.1)
    .from(q('[data-p="bp"]'), { drawSVG: 0, duration: 0.6, ease: 'power1.inOut', stagger: 0.08 }, at + 0.5)
    .from(q('[data-p="fill"], [data-p="floor"]'), { opacity: 0, duration: 0.6 }, at + 1.5)
    .from(q('[data-p="dept"]'), { opacity: 0, scale: 0.7, transformOrigin: '50% 50%', duration: 0.45, ease: 'back.out(1.8)', stagger: 0.1 }, at + 1.6)
    .from(q('[data-p="link"]'), { drawSVG: 0, ...DRAW, stagger: 0.1 }, at + 1.9)
    .from(q('[data-p="bar"]'), { scaleY: 0, transformOrigin: '50% 100%', duration: 0.5, ease: 'power2.out', stagger: 0.06 }, at + 2.3)
    .from(q('[data-p="shackle"]'), { y: -5, duration: 0.4, ease: 'bounce.out' }, at + 2.4)

  const idle = gsap.timeline({ paused: true, repeat: -1, repeatDelay: 0.6 })
  flow(gsap, idle, q('[data-p="pulse"]'), q('[data-p="link"]'), [0, 0.15, 0.3, 0.45], 0.8)
  idle.to(q('[data-p="guide"]'), { strokeDashoffset: -18, duration: 1.6, ease: 'none' }, 0)
    .to(q('[data-p="bar"]'), { scaleY: 0.7, transformOrigin: '50% 100%', duration: 0.4, yoyo: true, repeat: 1, stagger: 0.08 }, 0.9)
  return idle
}

function sol03(gsap, q, tl, at) {
  tl.from(q('[data-p="module"]'), {
    x: (i, el) => Number(el.dataset.dx),
    y: (i, el) => Number(el.dataset.dy),
    rotation: (i, el) => Number(el.dataset.r),
    transformOrigin: '50% 50%',
    opacity: 0,
    duration: 0.9,
    ease: 'power3.out',
    stagger: 0.1,
  }, at)
    .from(q('[data-p="link"]'), { drawSVG: 0, ...DRAW, stagger: 0.09 }, at + 1.0)
    .from(q('[data-p="badge"]'), { scale: 0, transformOrigin: '50% 50%', duration: 0.4, ease: 'back.out(2)', stagger: 0.12 }, at + 1.8)
    .from(q('[data-p="wave"]'), { opacity: 0, duration: 0.3, stagger: 0.12 }, at + 2.1)

  const idle = gsap.timeline({ paused: true, repeat: -1, repeatDelay: 0.3 })
  flow(gsap, idle, q('[data-p="pulse"]'), q('[data-p="link"]'), [0, 0.6, 0.2, 0.9, 0.4, 1.1])
  idle.fromTo(q('[data-p="wave"]'), { opacity: 0.2 }, { opacity: 1, duration: 0.3, yoyo: true, repeat: 1, stagger: 0.15, immediateRender: false }, 0)
    .to(q('[data-p="badge"]'), { scale: 1.12, transformOrigin: '50% 50%', duration: 0.3, yoyo: true, repeat: 1, stagger: 0.3 }, 1.0)
  return idle
}

const BUILDERS = [sol01, sol02, sol03]

// Each row's illustration gets its own stretch of the scrubbed timeline, so
// it builds while that row is on screen (the text reveals come from parallax.js).
const ROW_SPAN = 3.2

export function buildMotion({ gsap, root, reducedMotion }) {
  if (reducedMotion) return {}
  const intro = gsap.timeline({ paused: true })
  const rows = gsap.utils.selector(root)('[data-card]')
  const idles = rows.map((row, i) => BUILDERS[i](gsap, gsap.utils.selector(row), intro, i * ROW_SPAN))
  return { intro, idles }
}
