// LCG05 · the live product stage shared by the carousel (P04-C02) and its
// Explore details state (P04-C04). All five product illustrations live in one
// SVG; only the active one is visible. A change to the next or previous
// product morphs a shared stroke from one product's bridge shape into the
// other's (TR01–TR04, TR06), a jump of several products uses a light sweep.
// A product plays its animation once, then only its quiet idle loop; in the
// pinned carousel (scrub) the scroll plays it instead, forwards and back.
// Reduced motion and pause show still end poses and swap directly.
import { useEffect, useId, useLayoutEffect, useRef } from 'react'
import { getGSAP } from '../../core/animation/GSAPController'
import { ART_H, ART_T, ART_W, MIDNIGHT } from './art/common'
import { PRODUCTS } from './products'
import { getProductState, markPlayed } from './productState'

const N = PRODUCTS.length
const BRIDGE = 0.9 // seconds of shape morph between neighbours

// scrub (optional): () => ({ k, p }). The story of product k is then driven by
// the scroll (p from 0 to 1) instead of playing on a clock, and has no idle loop.
export default function ProductStage({ index, active = true, paused = false, reducedMotion = false, scrub = null, className }) {
  const uid = `lcg05${useId().replace(/[^a-zA-Z0-9]/g, '')}`
  const svgRef = useRef(null)
  const run = useRef({ intros: [], idles: [], shown: -1, tl: null })

  // Draw each product once and build its paused timelines.
  useLayoutEffect(() => {
    const { gsap } = getGSAP()
    const svg = svgRef.current
    const r = run.current
    const ctx = gsap.context(() => {
      PRODUCTS.forEach((p, i) => {
        const g = svg.querySelector(`[data-product="${i}"]`)
        g.innerHTML = p.art.markup(`${uid}-${p.art.id}`)
        const q = gsap.utils.selector(g)
        r.intros[i] = p.art.intro(gsap, q)
        r.idles[i] = p.art.idle(gsap, q)
        gsap.set(g, { autoAlpha: 0 })
      })
    }, svg)
    // Warm each story's timeline while the browser is idle: the first play
    // measures every path (draw and morph) and froze the product change for
    // up to 0.4 s (measured in Chrome). Running it to the end and back once
    // does that work early; a story already shown is left alone.
    const idle = window.requestIdleCallback ?? ((fn) => setTimeout(fn, 200))
    const cancelIdle = window.cancelIdleCallback ?? clearTimeout
    let handle = 0
    const warm = (i) => {
      if (i >= r.intros.length) return
      const tl = r.intros[i]
      if (tl && r.shown !== i && tl.progress() === 0 && !tl.isActive()) tl.progress(1, true).progress(0, true).pause()
      handle = idle(() => warm(i + 1), { timeout: 2000 })
    }
    handle = idle(() => warm(0), { timeout: 2000 })
    return () => {
      cancelIdle(handle)
      ctx.revert()
      Object.assign(r, { intros: [], idles: [], shown: -1, tl: null })
    }
  }, [uid])

  // Show the selected product. The cleanup finishes any running change at
  // once and stops all motion, so a fast scroll never leaves two products or
  // a half-morphed bridge on screen.
  useEffect(() => {
    const r = run.current
    if (!active || !r.intros.length) return undefined
    const { gsap } = getGSAP()
    const svg = svgRef.current
    const group = (i) => svg.querySelector(`[data-product="${i}"]`)
    const bridge = svg.querySelector('[data-bridge]')
    const sweep = svg.querySelector('[data-sweep]')
    const still = paused || reducedMotion

    const play = (i) => {
      if (scrub && !still) {
        // The scroll drives it (ticker below); start from the scroll's place.
        r.cur = null
        markPlayed(i)
        return
      }
      const played = getProductState().played.includes(i)
      if (still || played) {
        r.intros[i].progress(1).pause()
        markPlayed(i)
        if (!still) r.idles[i].play(0)
        return
      }
      r.intros[i].eventCallback('onComplete', () => {
        markPlayed(i)
        r.idles[i].play(0)
      })
      r.intros[i].play(0)
    }
    const show = (i) => {
      gsap.set(group(i), { autoAlpha: 1 })
      play(i)
    }
    const hide = (i) => {
      r.intros[i]?.pause()
      r.idles[i]?.pause()
    }

    // Scroll-driven story: follow the scroll with a light ease, so a wheel
    // step glides instead of jumping.
    const follow = (time, dt) => {
      if (r.shown < 0) return
      const { k, p } = scrub()
      if (k !== r.shown) return
      const tl = r.intros[k]
      const cur = r.cur ?? p
      const next = Math.abs(p - cur) < 0.0005 ? p : cur + (p - cur) * (1 - Math.exp(-dt / 1000 * 9))
      r.cur = next
      if (Math.abs(tl.progress() - next) > 1e-5) tl.progress(next).pause()
    }
    const driven = scrub && !still
    if (driven) gsap.ticker.add(follow)

    const from = r.shown
    const to = index
    if (from === to) {
      // Resume after pause or after the stage was off screen.
      if (!still && !driven) {
        if (getProductState().played.includes(to)) r.idles[to].play()
        else r.intros[to].play()
      }
    } else {
      r.shown = to
      if (from >= 0) hide(from)
      const step = from < 0 ? 0 : (to - from + N) % N
      const tl = gsap.timeline()
      r.tl = tl
      if (from < 0 || still) {
        if (from >= 0) tl.set(group(from), { autoAlpha: 0 })
        tl.call(show, [to])
        // fromTo, not from: the group was just hidden, so from() took
        // "hidden" as its end value and the first product never appeared.
        if (from < 0 && !still) tl.fromTo(group(to), { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.5 }, 0)
      } else if (step === 1 || step === N - 1) {
        const forward = step === 1
        const a = PRODUCTS[from].art
        const b = PRODUCTS[to].art
        tl.set(bridge, { attr: { d: forward ? a.bridge.out : a.bridge.in }, stroke: a.color.light, opacity: 0 })
          .to(group(from), { autoAlpha: 0, duration: 0.35, ease: 'power1.in' }, 0)
          .to(bridge, { opacity: 1, duration: 0.2 }, 0)
          .to(bridge, { morphSVG: forward ? b.bridge.in : b.bridge.out, stroke: b.color.light, duration: BRIDGE, ease: 'power2.inOut' }, 0.1)
          .call(show, [to], 0.1 + BRIDGE - 0.15)
          .to(bridge, { opacity: 0, duration: 0.3 }, 0.1 + BRIDGE - 0.1)
      } else {
        tl.set(sweep, { attr: { x: -400 }, opacity: 1 })
          .to(group(from), { autoAlpha: 0, duration: 0.3 }, 0)
          .to(sweep, { attr: { x: ART_W }, duration: 0.7, ease: 'power2.inOut' }, 0)
          .call(show, [to], 0.35)
          .set(sweep, { opacity: 0 })
      }
    }

    return () => {
      if (driven) gsap.ticker.remove(follow)
      r.tl?.progress(1)
      r.tl?.kill()
      r.tl = null
      r.intros.forEach((t) => t.pause())
      r.idles.forEach((t) => t.pause())
    }
  }, [index, active, paused, reducedMotion, scrub])

  const product = PRODUCTS[index]
  return (
    <svg
      ref={svgRef}
      className={className}
      viewBox={`0 0 ${ART_W} ${ART_H}`}
      preserveAspectRatio="xMidYMid meet"
      role="img"
      aria-label={`${product.name}: ${product.tagline}`}
      style={{ background: MIDNIGHT }}
    >
      <defs>
        <linearGradient id={`${uid}-sweep`} x1="0" x2="1" y1="0" y2="0">
          <stop offset="0" stopColor="#ffffff" stopOpacity="0" />
          <stop offset="0.5" stopColor="#ffffff" stopOpacity="0.16" />
          <stop offset="1" stopColor="#ffffff" stopOpacity="0" />
        </linearGradient>
        <radialGradient id={`${uid}-keylight`} cx="50%" cy="50%" r="50%">
          <stop offset="0" stopColor="#ffffff" stopOpacity="0.09" />
          <stop offset="1" stopColor="#ffffff" stopOpacity="0" />
        </radialGradient>
      </defs>
      {/* The camera: the carousel's scroll pushes it in a little while a
          product is on screen (P04-C02 Scene.jsx). */}
      <g data-camera>
        {PRODUCTS.map((p, i) => (
          <g key={p.id} data-product={i} />
        ))}
        <path data-bridge transform={ART_T} d="M0 0" fill="none" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" opacity="0" />
      </g>
      {/* A soft key light that travels across the glass with the scroll. */}
      <ellipse data-keylight cx="800" cy="380" rx="520" ry="420" fill={`url(#${uid}-keylight)`} style={{ mixBlendMode: 'screen' }} />
      <rect data-sweep x="-400" y="0" width="360" height={ART_H} fill={`url(#${uid}-sweep)`} opacity="0" />
    </svg>
  )
}
