// PHASE00 · Click an object on the desk and the camera moves in to it; Back,
// Escape, a click or a scroll moves it out again. Each move is a short
// Blender-rendered sequence (scripts/fly_to.py) that starts on the opening desk
// picture, so the objects are clickable only while that picture is showing.
// The open PC also leads inside it, to the overview.
import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { getGSAP, prefersReducedMotion } from '../../core/animation/GSAPController'
import { loadImage, releaseImage } from '../../core/loading/AssetLoader'
import { frameName, progressAt } from '../../core/rendering/FrameSequencePlayer'
import { useScene } from '../../core/rendering/SceneContext'
import { cappedDPR, projectAnchor } from '../../core/responsive/ViewportManager'
import { getLenis, scrollToY } from '../../core/scrolling/LenisProvider'
import { getScrollState, onProgress } from '../../core/scrolling/ScrollManager'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import { assetUrl } from '../../services/manifestService'
import { recordError } from '../../devtools/runtimeStats'
import DeskScreens from './DeskScreens'

const ZOOM_IN_SECONDS = 1.1
const ZOOM_OUT_SECONDS = 0.8
const PREPARE_SECONDS = 20 // longest wait for a section that prepares itself
const AT_START = 0.01 // scroll progress that still shows the opening picture
const MIN_TARGET = 44 // px, smallest comfortable touch target
// Objects that lead on into a section: the PC opens onto its overview (up
// to its finished text); the main monitor, once its dashboard has powered on, opens
// onto the products (LCG05), by itself after `auto` seconds or on a click.
// The left monitor leads into its own picture, the government city (LCG07);
// `prepare` starts loading that world during the zoom, and the way in waits for it.
const INSIDE = {
  pc: { scene: 'PC-OVERVIEW', trigger: 'scene:PC-OVERVIEW', via: 'scene:PHASE00', rest: 0.42, seconds: 4, label: 'Go inside the PC' },
  // The Codex Micro and the DGX Spark open onto their own groups (LCG03, LCG04): direct cuts.
  codex: { scene: 'section-2', trigger: null, label: 'Explore capabilities' },
  spark: { scene: 'section-8', trigger: null, label: 'Explore insights and AI' },
  // The router opens onto the clients' network (LCG06): a direct cut.
  router: { scene: 'section-5', trigger: null, label: 'Meet our clients' },
  // The products opening has no scrubbed build to play through: a direct cut.
  'monitor-main': { scene: 'P04-C01', trigger: null, label: 'Explore the products', auto: 3 },
  'monitor-left': { scene: 'LCG07', trigger: 'scene:TR_LCG06_to_LCG07', via: 'none', rest: 1.4, seconds: 10.6, label: 'Enter Government', auto: 1, prepare: () => import('../LCG07-Government/story/ready').then((m) => m.askForWorld()) },
}

// Objects that stand for a part of the site show its name instead of their own.
const TITLES = { pc: ['Explore MindPROS', 'Identity & Operations'], 'monitor-left': ['Government', 'Technology services'], router: ['Clients', 'The Living Network'] }

export default function DeskZoom() {
  const { config, manifest, anchors, stageEl, layout } = useScene()
  const { mobile } = useDeviceProfile()
  const zoom = manifest?.zoom
  const [atStart, setAtStart] = useState(true)
  const [active, setActive] = useState(null)
  // An object's own pictures for this screen where they exist.
  const move = zoom?.[mobile ? 'mobile' : 'desktop']?.[active] || zoom
  const [phase, setPhase] = useState('idle') // idle (also while loading) | moving | open
  const canvasRef = useRef(null)
  const backRef = useRef(null)
  const returnFocus = useRef(null)
  const player = useRef({ frames: null, at: 0, tween: null })
  const rectRef = useRef(null)

  // Which zoom picture is on screen, for the live monitor content.
  const getZoom = useCallback(() => {
    const { frames, at } = player.current
    if (!frames || !active || !move) return null
    const last = move.count - 1
    const index = frames.length < 2 ? last : Math.round(at)
    return { item: active, frame: move.start + index, progress: index / last }
  }, [active, move])

  const draw = useCallback(() => {
    const canvas = canvasRef.current
    const rect = rectRef.current
    const { frames, at } = player.current
    if (!canvas || !rect || !frames) return
    const { clientWidth, clientHeight } = canvas.parentElement
    const dpr = cappedDPR(2)
    const width = Math.max(1, Math.round(clientWidth * dpr))
    const height = Math.max(1, Math.round(clientHeight * dpr))
    if (canvas.width !== width) canvas.width = width
    if (canvas.height !== height) canvas.height = height
    const ctx = canvas.getContext('2d', { alpha: false })
    ctx.fillStyle = '#000'
    ctx.fillRect(0, 0, width, height)
    ctx.drawImage(frames[Math.round(at)].image, rect.x * dpr, rect.y * dpr, rect.width * dpr, rect.height * dpr)
  }, [])

  useLayoutEffect(() => {
    rectRef.current = layout?.rect ?? null
    draw()
  }, [layout, draw])

  useEffect(() => {
    const update = (progress) => setAtStart(progress <= AT_START)
    update(getScrollState(config.sceneId).progress)
    return onProgress(config.sceneId, update)
  }, [config.sceneId])

  const play = useCallback((to, seconds, onComplete) => {
    const p = player.current
    p.tween?.kill()
    p.tween = getGSAP().gsap.to(p, { at: to, duration: seconds, ease: 'none', onUpdate: draw, onComplete })
  }, [draw])

  const close = useCallback(() => {
    const p = player.current
    if (!p.frames || p.frames.length < 2) {
      setActive(null)
      return
    }
    setPhase('moving')
    // Reversing halfway in takes only the time already travelled.
    play(0, ZOOM_OUT_SECONDS * (p.at / (p.frames.length - 1)), () => setActive(null))
  }, [play])

  // From the close-up straight to the scene it leads to, which then plays.
  const goInside = () => {
    const inside = INSIDE[active]
    const section = inside && document.getElementById(inside.scene)
    if (!section) {
      close()
      return
    }
    returnFocus.current = null
    const { gsap, ScrollTrigger } = getGSAP()
    const trigger = ScrollTrigger.getById(inside.trigger)
    setActive(null)
    getLenis()?.start()
    if (!trigger || prefersReducedMotion()) {
      section.scrollIntoView({ behavior: 'instant' })
      return
    }
    // Scroll through the scene for the visitor until they touch anything.
    const stop = new AbortController()
    // The close-up is one of the scroll pictures of the desk: go on from there.
    const desk = ScrollTrigger.getById(inside.via)
    const pictures = (mobile && manifest.mobile) || manifest.desktop
    const reached = progressAt(Math.min(1, (move.start + move.count - 1 - (pictures.start ?? 0)) / (pictures.count - 1)), pictures.pace)
    const at = { y: desk ? desk.start + (desk.end - desk.start) * reached : trigger.start }
    const step = () => scrollToY(at.y, { immediate: true })
    step()
    const tween = gsap.to(at, {
      y: trigger.start + (trigger.end - trigger.start) * inside.rest,
      duration: inside.seconds,
      delay: 0.3,
      ease: 'none',
      onUpdate: step,
      onComplete: () => stop.abort(),
    })
    for (const type of ['wheel', 'touchstart', 'pointerdown', 'keydown']) {
      window.addEventListener(type, () => { tween.kill(); stop.abort() }, { passive: true, signal: stop.signal })
    }
  }
  const goInsideRef = useRef(goInside)
  useEffect(() => {
    goInsideRef.current = goInside
  })

  // The main monitor leads on by itself once its dashboard has powered on.
  useEffect(() => {
    const auto = INSIDE[active]?.auto
    if (phase !== 'open' || !auto) return undefined
    let left = false
    const after = (seconds) => new Promise((resolve) => { setTimeout(resolve, seconds * 1000) })
    const prepared = Promise.race([INSIDE[active].prepare?.(), after(PREPARE_SECONDS)]).catch(() => {})
    Promise.all([after(auto), prepared]).then(() => { if (!left) goInsideRef.current() })
    return () => { left = true }
  }, [active, phase])

  // Load the move, hold the page still and play it.
  useEffect(() => {
    if (!active || !move) return undefined
    const p = player.current
    const controller = new AbortController()
    let loaded = []
    const urlFor = (i) => assetUrl(manifest.publicDir, frameName(move.pattern.replace('{item}', active), i), manifest.asset_version)
    const last = move.start + move.count - 1
    const wanted = prefersReducedMotion() ? [last] : Array.from({ length: move.count }, (_, i) => move.start + i)
    getLenis()?.stop()
    INSIDE[active]?.prepare?.().catch(() => {}) // the section itself reports a failed load
    Promise.all(wanted.map((i) => loadImage(urlFor(i), { signal: controller.signal }).then((frame) => {
      if (controller.signal.aborted) releaseImage(frame.image)
      else loaded.push(frame)
      return frame
    }))).then((frames) => {
      if (controller.signal.aborted) return
      p.frames = frames
      p.at = 0
      draw()
      if (frames.length < 2) {
        setPhase('open')
        return
      }
      setPhase('moving')
      play(frames.length - 1, ZOOM_IN_SECONDS, () => setPhase('open'))
    }).catch((error) => {
      if (controller.signal.aborted) return
      recordError(config.sceneId, `zoom ${active}: ${error.message}`)
      setActive(null)
    })
    return () => {
      controller.abort()
      p.tween?.kill()
      p.frames = null
      loaded.forEach((frame) => releaseImage(frame.image))
      loaded = []
      getLenis()?.start()
      setPhase('idle')
    }
  }, [active, move, manifest, config.sceneId, draw, play])

  // Escape or a scroll gesture moves back out instead of scrolling the page.
  useEffect(() => {
    if (!active) return undefined
    const onKey = (event) => {
      if (event.key === 'Escape') close()
    }
    const onScroll = (event) => {
      event.preventDefault()
      if (phase === 'open') close()
    }
    window.addEventListener('keydown', onKey)
    window.addEventListener('wheel', onScroll, { passive: false })
    window.addEventListener('touchmove', onScroll, { passive: false })
    return () => {
      window.removeEventListener('keydown', onKey)
      window.removeEventListener('wheel', onScroll)
      window.removeEventListener('touchmove', onScroll)
    }
  }, [active, phase, close])

  useEffect(() => {
    if (phase === 'open') backRef.current?.focus({ preventScroll: true })
    if (phase === 'idle' && !active) {
      returnFocus.current?.focus({ preventScroll: true })
      returnFocus.current = null
    }
  }, [phase, active])

  if (!zoom || !stageEl || !layout) return null
  const targets = anchors.filter((a) => Array.isArray(a.box) && a.box.length === 4)
  const showing = phase === 'moving' || phase === 'open'
  const label = targets.find((a) => a.id === active)?.label
  const canEnter = Boolean(INSIDE[active]) && phase === 'open'

  return createPortal(
    <>
      <div className={`absolute inset-0 ${atStart && !showing ? 'pointer-events-none' : 'invisible'}`}>
        {targets.map((a) => {
          const { left, top } = projectAnchor(a.x, a.y, layout.rect)
          const width = Math.max(MIN_TARGET, (a.box[2] - a.box[0]) * layout.rect.width)
          const height = Math.max(MIN_TARGET, (a.box[3] - a.box[1]) * layout.rect.height)
          return (
            <button
              key={a.id}
              type="button"
              data-zoom={a.id}
              className={`mp-zoom-target ${active === a.id ? 'is-loading' : ''}`}
              style={{ left, top, width, height }}
              aria-label={`Look closer: ${a.label}`}
              onClick={(event) => {
                if (active) return
                returnFocus.current = event.currentTarget
                setActive(a.id)
              }}
            >
              <span className="mp-zoom-label" aria-hidden="true">
                {active === a.id ? 'Loading…' : TITLES[a.id]?.[0] ?? a.label}
                {active !== a.id && TITLES[a.id] && <span>{TITLES[a.id][1]}</span>}
              </span>
            </button>
          )
        })}
        {!active && <p className="mp-zoom-hint">Scroll to explore <span aria-hidden="true">·</span> Select an object to look closer</p>}
      </div>
      <div className={`absolute inset-0 ${canEnter ? 'cursor-zoom-in' : 'cursor-zoom-out'} ${showing ? '' : 'invisible'}`} onClick={canEnter ? goInside : close}>
        <canvas ref={canvasRef} className="block h-full w-full" aria-hidden="true" />
      </div>
      <DeskScreens getZoom={getZoom} />
      {canEnter && <button type="button" className="mp-zoom-inside" onClick={goInside}>{INSIDE[active].label}</button>}
      <button
        ref={backRef}
        type="button"
        className={`mp-zoom-back ${phase === 'open' ? 'is-open' : ''} ${showing ? '' : 'invisible'}`}
        aria-label={`Back to the desk${label ? ` from ${label}` : ''}`}
        onClick={close}
      >
        ← Back to desk
      </button>
    </>,
    stageEl,
  )
}
