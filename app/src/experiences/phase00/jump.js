// Goes to a scene directly: the picture dims to black, the page moves, and the
// scene lights up at a place where its text can be read.
import { getGSAP, prefersReducedMotion } from '../../core/animation/GSAPController'
import { scrollToY } from '../../core/scrolling/LenisProvider'
import { onTravelEnd, travel } from '../../core/scrolling/Travel'
import { sceneStats } from '../../devtools/runtimeStats'
import { filmIsDrawn, rollIn } from './rollIn'

const DARK = 0.35 // seconds of black in which the pictures of the new place load
const LOADING = 4 // seconds: longest wait in black for the first picture of a section
const LAST = 2.5 // story seconds of the way to a topic that are played

// Share of each scene's scroll at which its introduction is on screen.
const ARRIVE = {
  'PC-OVERVIEW': 0.42,
  'P01-C01': 0.88,
  'P02-C01': 0.56,
  'P02-C02': 0.16,
  'P01-C02': 0.14,
  'P03-C03': 0.18,
  'P01-C06': 0.12,
  'P06-C05': 0.17,
  'P06-C06': 0.16,
  'PC-EXIT': 1,
}

// Scroll position of a share of a scene. Still pages (reduced motion) have no trigger;
// share null means the place of the element itself.
export const startOf = (id, share = 0) => {
  const trigger = getGSAP().ScrollTrigger.getById(`scene:${id}`)
  if (trigger && share !== null) return trigger.start + (trigger.end - trigger.start) * share
  const el = document.getElementById(id)
  return el ? el.getBoundingClientRect().top + window.scrollY : Infinity
}

let cover = null
let dimming = null

// Dims to black, runs fn there, and lights up again. A second call takes the black over.
function behindBlack(fn) {
  dimming?.kill()
  if (!cover) {
    cover = document.createElement('div')
    cover.className = 'mp-jump-cover'
    cover.setAttribute('aria-hidden', 'true')
    cover.style.opacity = 0
    document.body.append(cover)
  }
  dimming = getGSAP().gsap.timeline({ onComplete: () => { cover.remove(); cover = null; dimming = null } })
    .to(cover, { opacity: 1, duration: 0.35, ease: 'power1.in' })
    .add(fn)
    .to(cover, { opacity: 0, duration: 0.6, ease: 'power1.out' }, `+=${DARK}`)
}

export function jumpTo(sceneId, share = ARRIVE[sceneId]) {
  if (prefersReducedMotion()) {
    document.getElementById(sceneId)?.scrollIntoView({ behavior: 'instant' })
    return
  }
  behindBlack(() => scrollToY(startOf(sceneId, share), { immediate: true }))
}

// Goes to another section and plays its opening from the start, with its text, until the
// visitor touches anything. start and end: [scene, share of its scroll], seconds: of the
// opening. Without an end the section is an ordinary page, whose own entrance plays again.
export function enterSection({ start, end, seconds }) {
  const [id, share] = start
  if (prefersReducedMotion()) {
    jumpTo(id === 'PHASE00' ? end[0] : id)
    return
  }
  const { gsap, ScrollTrigger } = getGSAP()
  behindBlack(() => {
    const mine = dimming
    if (!end) {
      scrollToY(startOf(id, null), { immediate: true })
      gsap.delayedCall(DARK, () => document.getElementById(id)?.querySelector('[data-scene-stage]')?.dispatchEvent(new Event('mindpros:enter')))
      return
    }
    // Black until the first picture is there. The PC's opening is the way in from the desk.
    mine.pause()
    const { travel: roll, listen } = rollIn({ seconds }, ScrollTrigger.getById(`scene:${id}`), startOf(id, share), { y: startOf(...end), delay: DARK, paused: true })
    listen()
    const drawn = id === 'PHASE00' ? () => sceneStats(id).frame < 12 : filmIsDrawn
    const until = performance.now() + LOADING * 1000
    const look = () => {
      const taken = dimming !== mine // another click
      if (!taken && !drawn() && performance.now() < until) return
      gsap.ticker.remove(look)
      if (taken) {
        roll.kill()
        return
      }
      roll.play()
      mine.resume()
    }
    gsap.ticker.add(look)
  })
}

const mix = (a, b, k) => a + (b - a) * k
const shareOf = (y, id) => {
  const [from, to] = [startOf(id), startOf(id, 1)]
  return Math.min(1, Math.max(0, (y - from) / (to - from)))
}

// The way through a section whose pictures follow a story clock (story/clock.js).
// Extra scroll on one picture takes no time.
export const storyWay = ({ SCENES, lengthTo, sceneLength, timeAt }) => ({
  timeOf(y) {
    const scene = SCENES.findLast(({ id }) => y >= startOf(id)) ?? SCENES[0]
    return timeAt(scene, shareOf(y, scene.id))
  },
  placeOf(T) {
    const scene = SCENES.find(({ to }) => T <= to) ?? SCENES.at(-1)
    return startOf(scene.id, (lengthTo(T) - lengthTo(scene.from)) / sceneLength(scene))
  },
})

// The same for scenes that play their pictures evenly over their scroll: [{ scene, seconds }].
export function evenWay(list) {
  let from = 0
  const scenes = list.map(({ scene, seconds }) => ({ id: scene, from, seconds, to: (from += seconds) }))
  return {
    timeOf(y) {
      const { id, from: start, seconds } = scenes.findLast((s) => y >= startOf(s.id)) ?? scenes[0]
      return start + shareOf(y, id) * seconds
    },
    placeOf(T) {
      const { id, from: start, seconds } = scenes.find(({ to }) => T <= to) ?? scenes.at(-1)
      return startOf(id, (T - start) / seconds)
    },
  }
}

// An ordinary page: one screen height a second.
export const pageWay = {
  timeOf: (y) => y / window.innerHeight,
  placeOf: (T) => T * window.innerHeight,
}

// Goes to a scene by playing the last seconds of the way there, without text
// (Travel.js): forwards from an earlier place, backwards from a later one.
// What comes before them is skipped behind black.
// then: what plays from there. The way there is skipped: behind black, it starts with the scene itself.
// last: story seconds of the way that are played.
export function travelTo(way, sceneId, share = ARRIVE[sceneId], then = null, last = LAST) {
  if (prefersReducedMotion()) {
    jumpTo(sceneId)
    return
  }
  const now = way.timeOf(window.scrollY)
  const to = way.timeOf(startOf(sceneId, share))
  const from = then ? to : Math.min(to + last, Math.max(to - last, now))
  const play = (wait) => {
    let there = false
    travel((k) => {
      there = k === 1
      return there ? startOf(sceneId, share) : way.placeOf(mix(from, to, k))
    }, Math.abs(to - from), wait)
    if (!then) return
    const off = onTravelEnd(() => {
      off()
      if (there) then()
    })
  }
  if (from === now && !cover) play(0)
  else behindBlack(() => play(DARK))
}
