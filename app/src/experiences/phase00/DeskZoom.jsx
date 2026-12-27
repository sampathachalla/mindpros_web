// PHASE00 · Click an object on the desk and the camera moves in to it; Back,
// Escape, a click or a scroll moves it out again. Each move is a short
// Blender-rendered sequence (scripts/fly_to.py) that starts on the opening desk
// picture, so the objects are clickable only while that picture is showing.
// The open PC also leads inside it, to the overview. "Back to desk" in a section
// plays the move of its device backwards (`leaveRef`, called by BackToDesk.jsx).
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { getGSAP, prefersReducedMotion } from '../../core/animation/GSAPController'
import { loadImage, releaseImage } from '../../core/loading/AssetLoader'
import { frameName } from '../../core/rendering/FrameSequencePlayer'
import { useScene } from '../../core/rendering/SceneContext'
import { cappedDPR, fitRect, projectAnchor } from '../../core/responsive/ViewportManager'
import { getLenis, scrollToY } from '../../core/scrolling/LenisProvider'
import { clamp01, getScrollState, onProgress } from '../../core/scrolling/ScrollManager'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import { assetUrl } from '../../services/manifestService'
import { recordError, sceneStats } from '../../devtools/runtimeStats'
import { cancelArrival, setArriving, textStands, useArriving } from './arrival'
import DeskNav from './DeskNav'
import DeskScreens from './DeskScreens'
import { titleOf } from './deskLinks'
import PcArrival from './PcArrival'
import { productsPlace } from './productsPlace'
import { placeOf as capabilitiesPlace } from '../LCG03-Capabilities/story/film'
import { placeOf as clientsPlace } from '../LCG06-Clients/story/film'
import { upright as governmentUpright, wide as governmentWide } from '../LCG07-Government/story/film'
import { Overlay as GovernmentTitle } from '../LCG07-Government/transitions/TR_LCG06_to_LCG07'
import { Overlay as ContactText } from '../LCG09-Connectivity/components/P09-C01-ContactIntroduction'
import { placeOf as peoplePlace } from '../LCG08-People/story/film'
import { placeOf as contactPlace } from '../LCG09-Connectivity/story/film'
import Arrow from '../../components/Arrow'

const ZOOM_IN_SECONDS = 1.1
const ZOOM_OUT_SECONDS = 0.8
const LEAVE_SECONDS = 5 // longest wait for the pictures of the way back
const PREPARE_SECONDS = 20 // longest wait for a section that prepares itself
const AT_START = 0.01 // scroll progress that still shows the opening picture
const MIN_TARGET = 44 // px, smallest comfortable touch target
const REST = 0.4 // seconds on the close-up before the way in starts
const CLOCK_LAG = 0.14 // seconds by which a section's clock follows the scroll
const SWAP_SECONDS = 0.3 // the last pictures of a running move fade into the section's film
const HOLD_SECONDS = 8 // longest wait for a section's film to be drawn under the held picture

// Gets the first pictures of a section's film on their way during the zoom.
const warm = (film, first = 0) => film.then(({ frameUrl }) => Promise.all(Array.from({ length: 30 }, (_, i) => fetch(frameUrl(first + i)))))

// Slows down to a stop.
const settle = (t) => Math.sin((t * Math.PI) / 2)

// The camera stops slowly, so the last part into the PC has pictures of its own, closer
// together (`settle` in the manifest; scripts/settle_pictures.py): `at` says where each lies
// between the scroll pictures. Until the next one is due a picture grows by its share of
// the step: how much larger the next scroll picture is, and how far it lies to the side
// and down (shares of the picture's size, measured in the pictures).
const STEPS_FROM = 84
// The main monitor is seen from the front, so its few pictures grow into each other the
// same way (zoom.steps in the manifest).
const STEPS = [
  [0.0258, 0.0051, -0.0014], [0.0266, 0.0053, -0.0016], [0.0272, 0.0054, -0.0015], [0.0226, 0.0042, 0.0001],
  [0.0226, 0.0041, 0.0003], [0.0228, 0.0041, 0.0005], [0.0229, 0.0039, 0.0006], [0.0236, 0.0039, 0.0009],
  [0.0251, 0.0042, 0.0011], [0.0265, 0.0045, 0.0013], [0.0276, 0.0048, 0.0015], [0.0286, 0.005, 0.0016],
]

// Objects that lead on into a section, by themselves after the zoom: the page then
// plays the section's opening, from `trigger` on for `rest` of its length, up to where
// its text can be read. On the main monitor the products' carousel (LCG05 Scene00000)
// fades into the products opening during the move, which ends with the monitor as large
// as the page (`place`): no trigger, the page changes over to that section in one step.
// `prepare` starts loading a section during the zoom, and the way in waits for it.
// The moves to the objects (scripts/fly_to_film.py and fly_to_section.py) end on a picture
// of the section's own film: `place` is where that film stands on the screen, `from` the
// share of `trigger` at which it shows that picture, and `fly` the seconds of the move.
// The PC plays the scroll pictures of the desk to the last one, which is the first of the
// overview (`via`): one move without a stop. `textAt`: when the overview's text and topics
// start to come in; phones, with an upright overview, show them after the move.
// The left monitor, the router, the Spark, the webcam and the keyboard `run`: the film starts `lead` seconds into the move, the camera joins it
// at `join` (share of the move) and never stops. The page is at the section from the start,
// under the desk's stage, so the section's title (`Text`) comes in during the move.
// `lag`: seconds by which that section's clock follows the scroll, where it is not CLOCK_LAG.
const INSIDE = {
  pc: { scene: 'PC-OVERVIEW', trigger: 'scene:PC-OVERVIEW', via: 'scene:PHASE00', rest: 0.42, seconds: 2.6, auto: 0, fly: 3.2, ease: settle, textAt: 1.4 },
  // 6.6 s into the film of 24 pictures a second.
  codex: { scene: 'section-2', trigger: 'scene:P03-C01', via: 'none', from: 0.66, rest: 0.8, seconds: 1.8, auto: 0, fly: 2, place: capabilitiesPlace, prepare: () => warm(import('../LCG03-Capabilities/story/film'), 158) },
  // The DGX Spark (LCG04, 184 s into the shared film): the film moves towards the device from its
  // first second on, and the camera goes over into that move (scripts/fly_to_section.py).
  spark: { scene: 'section-8', trigger: 'scene:P07-C01', via: 'none', rest: 0.8, seconds: 8, fly: 2.6, runs: { lead: 1, join: 69 / 78 }, place: capabilitiesPlace, prepare: () => warm(import('../LCG03-Capabilities/story/film'), 184 * 24) },
  // The router opens (LCG06) while the camera is still on its way: 45 pictures of the click,
  // then 15 of the opening (scripts/router_open.py), 30 a second. Its section plays on up to the first text.
  router: { scene: 'section-5', trigger: 'scene:LCG06-ENTER', via: 'none', rest: 3.22, seconds: 11.6, fly: 2, runs: { lead: 1.5, join: 0.75, lag: 0.11 }, place: (box, phone, T = 0) => clientsPlace(box, phone, T), prepare: () => warm(import('../LCG06-Clients/story/film')) },
  'monitor-main': { scene: 'P04-C01', trigger: null, auto: 0, fly: 2.4, place: productsPlace },
  'monitor-left': { scene: 'LCG07', trigger: 'scene:TR_LCG06_to_LCG07', via: 'none', rest: 1.4, seconds: 10.6, fly: 3.2, runs: { lead: 0.5, join: 54 / 64 }, Text: GovernmentTitle, place: (box, phone, T = 0) => (phone ? governmentUpright(box, T * 15) : governmentWide(box)), prepare: () => import('../LCG07-Government/story/ready').then((m) => m.askForWorld()) },
  // The webcam (LCG08) opens while the camera is still on its way. The film plays up to the
  // first text. The section shows only once it has begun (Follow in App.jsx), hence `from`.
  webcam: { scene: 'section-7', trigger: 'scene:LCG08-ENTER', via: 'none', from: 0.002, rest: 2.3, seconds: 7, fly: 2.8, runs: { lead: 1.1, join: 75 / 84, lag: 0.11 }, place: (box, phone) => peoplePlace(box, phone, 0), prepare: () => warm(import('../LCG08-People/story/film')) },
  // 2.6 s into the film of 15 pictures a second: the whole keyboard, still. It plays on to
  // the hold at 10.95 s: the text comes in during the move, and the keys light up at its end.
  keyboard: { scene: 'section-9', trigger: 'scene:TR_LCG08_to_LCG09', via: 'none', from: 0.87, rest: 1.845, seconds: 2.6, fly: 2.2, runs: { lead: 0.6, join: 1, lag: 0.11 }, Text: ContactText, place: (box, phone) => contactPlace(box, phone, 2.6), prepare: () => warm(import('../LCG09-Connectivity/story/film'), 39) },
}

// Where each picture of a move lies: 0, 1, 2 and so on, then those of the settling.
function spotsOf(move, settles) {
  const all = Array.from({ length: move.count }, (_, i) => i)
  return settles ? [...all.slice(0, move.settle.from + 1), ...move.settle.at, move.count - 1] : all
}

// The picture to show at a point of the move, and how far the camera is past it.
function pictureAt(spots, at, steps) {
  if (!steps || at < steps.from) return { picture: Math.round(at), past: 0 }
  const picture = spots.findLastIndex((spot) => spot <= at)
  return { picture, past: at - spots[picture] }
}

// Lets the pictures of a move go a few at a time: all at once would hold up the section's film,
// which is just starting to move on.
function releaseSlowly(frames) {
  const { gsap } = getGSAP()
  const next = () => {
    frames.splice(0, 2).forEach((frame) => releaseImage(frame.image))
    if (!frames.length) gsap.ticker.remove(next)
  }
  gsap.ticker.add(next)
}

// Whether a section's film is drawn in the middle of the screen.
function filmIsDrawn() {
  const middle = window.innerHeight / 2
  return [...document.querySelectorAll('[data-ready="true"]')].some((film) => {
    const { top, bottom } = film.getBoundingClientRect()
    if (top >= middle || bottom <= middle) return false
    film.style.transition = 'none' // its own fade-in would only be a wait here
    return true
  })
}

// Scrolls on through the scene for the visitor, from y, until they touch anything (`listen`).
function rollIn(inside, trigger, y, options) {
  const { gsap } = getGSAP()
  const stop = new AbortController()
  const at = { y }
  const step = () => scrollToY(at.y, { immediate: true })
  step()
  const travel = gsap.to(at, {
    y: trigger.start + (trigger.end - trigger.start) * inside.rest,
    duration: inside.seconds,
    delay: 0.3,
    ease: 'none',
    onUpdate: step,
    onComplete: () => stop.abort(),
    ...options,
  })
  const listen = () => {
    for (const type of ['wheel', 'touchstart', 'pointerdown', 'keydown']) {
      window.addEventListener(type, () => { travel.kill(); stop.abort() }, { passive: true, signal: stop.signal })
    }
  }
  return { travel, stop, listen }
}

// Keeps the last picture of the move on the screen until the section's film is drawn
// under it, then melts into that film. onShown runs as the melt starts.
function holdPicture(picture, onShown) {
  const { gsap } = getGSAP()
  const cover = Object.assign(document.createElement('canvas'), { width: picture.width, height: picture.height, ariaHidden: 'true' })
  cover.getContext('2d').drawImage(picture, 0, 0)
  cover.style.cssText = 'position:fixed;inset:0;z-index:30;width:100%;height:100%;pointer-events:none'
  document.body.append(cover)
  const until = performance.now() + HOLD_SECONDS * 1000
  const look = () => {
    if (performance.now() < until && !filmIsDrawn()) return
    gsap.ticker.remove(look)
    onShown()
    gsap.to(cover, { opacity: 0, duration: 0.5, ease: 'power1.inOut', onComplete: () => cover.remove() })
  }
  gsap.ticker.add(look)
}

export default function DeskZoom({ leaveRef }) {
  const { config, manifest, anchors, stageEl, layout } = useScene()
  const { mobile } = useDeviceProfile()
  const zoom = manifest?.zoom
  const [atStart, setAtStart] = useState(true)
  const [active, setActive] = useState(null)
  const [pointed, setPointed] = useState(null) // the object under the cursor, or focused
  // An object's own pictures for this screen where they exist.
  const pictures = (mobile && manifest?.mobile) || manifest?.desktop
  const move = active === 'pc' ? pictures : zoom?.[mobile ? 'mobile' : 'desktop']?.[active] || zoom
  const settles = active === 'pc' && Boolean(move?.settle)
  const own = zoom?.steps?.[active]
  const steps = useMemo(() => (own ? { from: 0, list: own } : settles ? { from: STEPS_FROM, list: STEPS } : null), [own, settles])
  const arriving = useArriving()
  const [running, setRunning] = useState(false) // the move plays over the section
  const [phase, setPhase] = useState('idle') // idle (also while loading) | moving | open
  const canvasRef = useRef(null)
  const backRef = useRef(null)
  const returnFocus = useRef(null)
  const leaving = useRef(false) // the way back to the desk from a section
  const entering = useRef(false) // the section is being shown: too late to move out again
  const hurry = useRef(false) // a scroll does not wait for the text
  const player = useRef({ frames: null, spots: [], at: 0, tween: null })
  const rectRef = useRef(null)
  const placeRef = useRef(null) // where the zoom picture is drawn

  // Which zoom picture is on screen, for the live monitor content.
  const getZoom = useCallback(() => {
    const { frames, at } = player.current
    if (!frames || !active || !move) return null
    const last = move.count - 1
    const here = frames.length < 2 ? last : at
    const grows = steps && here >= steps.from
    const index = grows ? Math.floor(here) : Math.round(here)
    const part = grows ? here - index : 0
    return { item: active, frame: move.start + index, part, progress: here / last, place: placeRef.current, melt: move.melt }
  }, [active, move, steps])

  const draw = useCallback(() => {
    const canvas = canvasRef.current
    const rect = rectRef.current
    const { frames, spots, at } = player.current
    if (!canvas || !rect || !frames) return
    const { clientWidth, clientHeight } = canvas.parentElement
    const dpr = cappedDPR(2)
    const width = Math.max(1, Math.round(clientWidth * dpr))
    const height = Math.max(1, Math.round(clientHeight * dpr))
    if (canvas.width !== width) canvas.width = width
    if (canvas.height !== height) canvas.height = height
    // From where the desk stands on the screen to where the section's film stands.
    // The PC keeps the framing of the scroll (FrameSequencePlayer.jsx).
    const arrive = active === 'pc' ? config.arrive : null
    const inside = INSIDE[active]
    const share = frames.length < 2 ? 1 : at / spots.at(-1)
    const T = inside?.runs ? Math.max(0, share * inside.fly - inside.runs.lead) : undefined
    const goal = arrive
      ? fitRect(clientWidth, clientHeight, move.width, move.height, arrive)
      : inside?.place?.({ width: clientWidth, height: clientHeight }, mobile, T) ?? rect
    const p = arrive ? clamp01((share - arrive.from) / (1 - arrive.from)) : clamp01(share / (inside?.runs?.join ?? 1))
    const k = p * p * (3 - 2 * p)
    const place = Object.fromEntries(['x', 'y', 'width', 'height'].map((side) => [side, rect[side] + (goal[side] - rect[side]) * k]))
    placeRef.current = place
    const ctx = canvas.getContext('2d', { alpha: false })
    ctx.fillStyle = '#000'
    ctx.fillRect(0, 0, width, height)
    const { picture, past } = frames.length < 2 ? { picture: 0, past: 0 } : pictureAt(spots, at, steps)
    const [grow, dx, dy] = (past && steps.list[Math.floor(at) - steps.from]) || [0, 0, 0]
    const size = 1 + grow * past
    ctx.drawImage(
      frames[picture].image,
      (place.x + place.width * (dx * past + (1 - size) / 2)) * dpr,
      (place.y + place.height * (dy * past + (1 - size) / 2)) * dpr,
      place.width * size * dpr,
      place.height * size * dpr,
    )
  }, [active, mobile, move, steps, config.arrive])

  useLayoutEffect(() => {
    rectRef.current = layout?.rect ?? null
    draw()
  }, [layout, draw])

  useEffect(() => {
    const update = (progress) => setAtStart(progress <= AT_START)
    update(getScrollState(config.sceneId).progress)
    return onProgress(config.sceneId, update)
  }, [config.sceneId])

  const play = useCallback((to, seconds, onComplete, ease = 'none') => {
    const p = player.current
    p.tween?.kill()
    p.tween = getGSAP().gsap.to(p, { at: to, duration: seconds, ease, onUpdate: draw, onComplete })
  }, [draw])

  const close = useCallback(() => {
    if (entering.current) return
    const p = player.current
    p.cue?.kill()
    cancelArrival()
    if (!p.frames || p.frames.length < 2) {
      setActive(null)
      return
    }
    setPhase('moving')
    // Reversing halfway in takes only the time already travelled.
    play(0, ZOOM_OUT_SECONDS * (p.at / p.spots.at(-1)), () => setActive(null))
  }, [play])

  // From the close-up straight to the scene it leads to, which then plays.
  const goInside = () => {
    if (entering.current) return
    const inside = INSIDE[active]
    const section = inside && document.getElementById(inside.scene)
    if (!section) {
      close()
      return
    }
    returnFocus.current = null
    const { gsap, ScrollTrigger } = getGSAP()
    const trigger = ScrollTrigger.getById(inside.trigger)
    let travel = null
    if (inside.place && trigger && !prefersReducedMotion()) holdPicture(canvasRef.current, () => travel?.play())
    const desk = trigger && !prefersReducedMotion() ? ScrollTrigger.getById(inside.via) : null
    if (!desk) setActive(null)
    getLenis()?.start()
    if (desk && config.arrive) {
      // The text is already there: once the overview has the same picture, the page
      // changes over to it in one step.
      // That waits until the text stands still: loading the overview may cost a moment.
      entering.current = true
      hurry.current = false
      const until = performance.now() + HOLD_SECONDS * 1000
      const change = () => {
        if (!textStands() && !hurry.current) return
        const { frame } = sceneStats(inside.scene)
        if (frame !== pictures.start + pictures.count - 1 && performance.now() < until) return
        gsap.ticker.remove(change)
        scrollToY(trigger.start + (trigger.end - trigger.start) * inside.rest, { immediate: true })
        setActive(null)
      }
      gsap.ticker.add(change)
      return
    }
    if (!trigger || prefersReducedMotion()) {
      // The text has already come in on the monitor: the section does not play it again.
      if (!trigger) {
        for (const { trigger: el, vars, animation } of ScrollTrigger.getAll()) {
          if (vars.once && section.contains(el)) animation?.progress(1)
        }
      }
      section.scrollIntoView({ behavior: 'instant' })
      return
    }
    const from = desk ? desk.end : trigger.start + (trigger.end - trigger.start) * (inside.from ?? 0)
    const roll = rollIn(inside, trigger, from, { paused: Boolean(inside.place || desk) })
    const { stop } = roll
    travel = roll.travel
    roll.listen()
    if (!desk) return
    // The last zoom picture stays until the page shows the same one under it.
    entering.current = true
    const until = performance.now() + HOLD_SECONDS * 1000
    const last = (pictures.start ?? 0) + pictures.count - 1
    const look = () => {
      const drawn = sceneStats(config.sceneId).frame === last && sceneStats(inside.scene).frame === 0
      if (!drawn && performance.now() < until) return
      gsap.ticker.remove(look)
      setActive(null)
      if (!stop.signal.aborted) travel.play()
    }
    gsap.ticker.add(look)
  }
  const goInsideRef = useRef(goInside)
  useEffect(() => {
    goInsideRef.current = goInside
  })

  // One click goes all the way in.
  useEffect(() => {
    const inside = INSIDE[active]
    if (phase !== 'open' || !inside) return undefined
    let left = false
    const after = (seconds) => new Promise((resolve) => { setTimeout(resolve, seconds * 1000) })
    const prepared = Promise.race([inside.prepare?.(), after(PREPARE_SECONDS)]).catch(() => {})
    Promise.all([after(inside.auto ?? REST), prepared]).then(() => { if (!left) goInsideRef.current() })
    return () => { left = true }
  }, [active, phase])

  // Load the move, hold the page still and play it.
  useEffect(() => {
    if (!active || !move) return undefined
    const p = player.current
    const controller = new AbortController()
    let loaded = []
    const urlFor = (spot, i) => assetUrl(manifest.publicDir, Number.isInteger(spot)
      ? frameName(move.pattern.replace('{item}', active), move.start + spot)
      : frameName(move.settle.pattern, i - move.settle.from - 1), manifest.asset_version)
    const last = move.count - 1
    const wanted = prefersReducedMotion() ? [last] : spotsOf(move, settles)
    p.spots = wanted
    getLenis()?.stop()
    // Leaving: the section dims to black while the pictures load, the page goes to
    // the top behind it, and the move plays backwards from the close-up.
    const out = leaving.current
    const { gsap, ScrollTrigger } = getGSAP()
    const cover = out ? Object.assign(document.createElement('div'), { className: 'mp-jump-cover', ariaHidden: 'true' }) : null
    const toTop = () => {
      getLenis()?.start()
      scrollToY(0, { immediate: true })
      getLenis()?.stop()
    }
    let late = 0
    let roll = null
    let begin = 0
    const inside = INSIDE[active]
    const trigger = inside?.runs && !out && wanted.length > 1 ? ScrollTrigger.getById(inside.trigger) : null
    // The page goes to the section under the desk's stage, and both cameras run together.
    const run = () => {
      const y = trigger.start + (trigger.end - trigger.start) * (inside.from ?? 0)
      entering.current = true
      stageEl.classList.add('mp-over-page')
      setRunning(true)
      getLenis()?.start()
      scrollToY(y, { immediate: true })
      begin = gsap.delayedCall(0.1, () => { // the section has come in by then
        play(last, inside.fly)
        roll = rollIn(inside, trigger, y, { delay: inside.runs.lead - (inside.runs.lag ?? CLOCK_LAG) })
        const until = performance.now() + HOLD_SECONDS * 1000
        const swap = () => {
          if (!filmIsDrawn() && performance.now() < until) {
            p.tween.pause()
            roll.travel.pause()
            p.cue = gsap.delayedCall(0.05, swap)
            return
          }
          p.tween.resume()
          roll.travel.resume()
          p.cue = gsap.to(stageEl, { opacity: 0, duration: SWAP_SECONDS, ease: 'none', onComplete: () => {
            roll.listen()
            roll = null // it goes on after the desk
            setActive(null)
          } })
        }
        p.cue = gsap.delayedCall(inside.fly - SWAP_SECONDS, swap)
      })
    }
    const ready = []
    if (out) {
      document.body.append(cover)
      ready.push(new Promise((resolve) => { gsap.fromTo(cover, { opacity: 0 }, { opacity: 1, duration: 0.3, ease: 'power1.in', onComplete: resolve }) }))
    } else {
      const prepared = inside?.prepare?.().catch(() => {}) // the section itself reports a failed load
      if (trigger) ready.push(Promise.race([prepared, new Promise((resolve) => { late = setTimeout(resolve, LEAVE_SECONDS * 1000) })]))
    }
    const pictures = Promise.all(wanted.map((spot, i) => loadImage(urlFor(spot, i), { signal: controller.signal }).then((frame) => {
      if (controller.signal.aborted) releaseImage(frame.image)
      else loaded.push(frame)
      return frame
    })))
    const inTime = out
      ? Promise.race([pictures, new Promise((_, reject) => { late = setTimeout(() => reject(new Error('the way back took too long')), LEAVE_SECONDS * 1000) })])
      : pictures
    Promise.all([inTime, ...ready]).then(([frames]) => {
      if (controller.signal.aborted) return
      p.frames = frames
      if (out) {
        toTop()
        p.at = last
        draw()
        setPhase('moving')
        gsap.to(cover, { opacity: 0, duration: 0.3, ease: 'power1.out', onComplete: () => cover.remove() })
        const { fly = ZOOM_IN_SECONDS, ease } = INSIDE[active] ?? {}
        play(0, fly, () => setActive(null), ease && ((t) => 1 - ease(1 - t)))
        return
      }
      p.at = 0
      draw()
      if (frames.length < 2) {
        setPhase('open')
        return
      }
      setPhase('moving')
      if (trigger) {
        run()
        return
      }
      play(last, INSIDE[active]?.fly ?? ZOOM_IN_SECONDS, () => setPhase('open'), INSIDE[active]?.ease)
      if (INSIDE[active]?.textAt && config.arrive) p.cue = gsap.delayedCall(INSIDE[active].textAt, () => setArriving(true))
    }).catch((error) => {
      if (controller.signal.aborted) return
      recordError(config.sceneId, `zoom ${active}: ${error.message}`)
      if (out) toTop()
      setActive(null)
    })
    return () => {
      controller.abort()
      clearTimeout(late)
      cover?.remove()
      leaving.current = false
      entering.current = false
      p.tween?.kill()
      p.cue?.kill()
      if (begin) begin.kill()
      roll?.travel.kill()
      setRunning(false)
      stageEl?.classList.remove('mp-over-page')
      if (stageEl) gsap.set(stageEl, { clearProps: 'opacity' })
      setArriving(false)
      p.frames = null
      releaseSlowly(loaded)
      loaded = []
      getLenis()?.start()
      setPhase('idle')
    }
  }, [active, move, settles, manifest, stageEl, config.sceneId, config.arrive, draw, play])

  // Escape or a scroll gesture moves back out instead of scrolling the page.
  useEffect(() => {
    if (!active) return undefined
    const onKey = (event) => {
      if (event.key === 'Escape') close()
    }
    const onScroll = (event) => {
      event.preventDefault()
      if (entering.current) {
        hurry.current = true
        event.stopImmediatePropagation() // the page may already run by itself
      }
      else if (phase === 'open') close()
    }
    window.addEventListener('keydown', onKey)
    window.addEventListener('wheel', onScroll, { passive: false, capture: true })
    window.addEventListener('touchmove', onScroll, { passive: false, capture: true })
    return () => {
      window.removeEventListener('keydown', onKey)
      window.removeEventListener('wheel', onScroll, { capture: true })
      window.removeEventListener('touchmove', onScroll, { capture: true })
    }
  }, [active, phase, close])

  useEffect(() => {
    if (phase === 'open') backRef.current?.focus({ preventScroll: true })
    if (phase === 'idle' && !active) {
      returnFocus.current?.focus({ preventScroll: true })
      returnFocus.current = null
    }
  }, [phase, active])

  const open = (id, element) => {
    if (active) return
    returnFocus.current = element
    setPointed(null)
    setActive(id)
  }

  // Starts the way back from a section. False: no camera move, the page just goes up.
  const goBack = (id) => {
    if (active) return true
    if (!zoom || !layout || prefersReducedMotion()) return false
    returnFocus.current = null
    leaving.current = true
    setPointed(null)
    setActive(id)
    return true
  }
  useEffect(() => {
    leaveRef.current = goBack
    return () => { leaveRef.current = null }
  })

  if (!zoom || !stageEl || !layout) return null
  const targets = anchors.filter((a) => Array.isArray(a.box) && a.box.length === 4)
  const showing = phase === 'moving' || phase === 'open'
  const label = targets.find((a) => a.id === active)?.label
  const Text = INSIDE[active]?.Text
  const canEnter = Boolean(INSIDE[active]) && phase === 'open'

  return createPortal(
    <>
      <div className={`absolute inset-0 z-[1] ${atStart && !showing ? 'pointer-events-none' : 'invisible'}`}>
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
              aria-label={`${titleOf(a.id) ?? 'Look closer'}: ${a.label}`}
              onPointerEnter={() => setPointed(a.id)}
              onPointerLeave={() => setPointed(null)}
              onFocus={(event) => { if (event.currentTarget.matches(':focus-visible')) setPointed(a.id) }}
              onBlur={() => setPointed(null)}
              onClick={(event) => open(a.id, event.currentTarget)}
            >
              {titleOf(a.id) && (
                <span className="mp-zoom-title" aria-hidden="true">
                  {titleOf(a.id).split(' ').map((word, i) => <span key={word}><span style={{ '--i': i }}>{word}</span></span>)}
                </span>
              )}
            </button>
          )
        })}
      </div>
      <div className={`absolute inset-0 cursor-pointer ${showing ? '' : 'invisible'}`} onClick={canEnter ? goInside : close}>
        <canvas ref={canvasRef} className="block h-full w-full" aria-hidden="true" />
      </div>
      <DeskScreens getZoom={getZoom} />
      {arriving && <PcArrival />}
      {running && Text && <div className="mp-section-text" aria-hidden="true" inert><Text /></div>}
      <button
        ref={backRef}
        type="button"
        className={`mp-btn mp-btn-plain mp-zoom-back ${phase === 'open' && !arriving ? 'is-open' : ''} ${showing ? '' : 'invisible'}`}
        aria-label={`Back to the desk${label ? ` from ${label}` : ''}`}
        onClick={close}
      >
        <Arrow to="left" /> Back
      </button>
      <DeskNav shown={atStart && !showing} lit={active ?? pointed} onSelect={open} />
    </>,
    stageEl,
  )
}
