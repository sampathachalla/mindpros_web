// LCG03 + LCG04 · direct ways through the story: the links between components
// and the buttons on the overviews. Each one remembers where the visitor came
// from (core/navigation), and the way back is offered while they are there.
import { getGSAP, prefersReducedMotion } from '../../../core/animation/GSAPController'
import { peekOrigin, popOrigin, pushOrigin } from '../../../core/navigation/NavigationHistory'
import { scrollToY } from '../../../core/scrolling/LenisProvider'
import { getScrollState } from '../../../core/scrolling/ScrollManager'
import { clock, goTo, play, SCENES, story } from '../story/clock'
import { CHOICES, HOLD, HOPS, KEYS } from '../story/keys'

const { shots } = story
const at = (shot, seconds) => shots[shot].from + seconds

// way id -> shot it opens, where the visit ends, and the name of the place to go back to.
const WAYS = {
  'TR_P03-C02_to_P10': { shot: '03', until: '05D', back: 'capabilities' },
  'TR_P03-C02_to_P11': { shot: '08', until: '10D', back: 'capabilities' },
  'TR_P07-C02_to_P11': { shot: '08', until: '10D', back: 'insights' },
  'TR_P07-C02_to_P10': { shot: '03', until: '05D', back: 'insights' },
  'TR_P07-C02_to_P03': { shot: '01', until: '02F', back: 'insights' },
  'TR_P07-C02_to_P05': { scene: 'P05-C01', back: 'insights' },
  'TR_P04-C05_to_P11': { shot: '08', until: '10D', back: 'products' },
}
for (const { items } of CHOICES) for (const { shot } of items) WAYS[`CHOICE_${shot}`] = { shot, until: shot, back: 'overview' }

// Story time at which the text of a shot can be read. First shots open with their component heading.
const HEADED = new Set(['02A', '04A', '05A', '07A', '09A', '10A'])
const reads = (shot, choice) => at(shot, (shots[shot].enter ?? 0) + (choice && HEADED.has(shot) ? 4 : 1.3))

// The six keys: the camera flies in from the overview, and out to it again.
const keyOf = (way) => KEYS.findIndex(({ shot }) => way === `CHOICE_${shot}`)
function flyIn(i) {
  const over = i ? HOPS[i - 1].from + HOLD : 8.8
  if (goTo(over)) play(over, reads(KEYS[i].shot, true))
  else open(KEYS[i].shot, true) // still pages: go to the text
}
function flyOut(i) {
  const leave = shots[KEYS[i].shot].to - shots[KEYS[i].shot].exit
  if (goTo(leave)) play(leave, HOPS[i].from + 2.2)
}

let cover = null
// The picture dims, the page moves, the new place lights up.
function dimmed(move) {
  if (prefersReducedMotion()) {
    move()
    return
  }
  if (cover) return
  cover = document.createElement('div')
  cover.className = 'mp-jump-cover'
  cover.setAttribute('aria-hidden', 'true')
  document.body.append(cover)
  getGSAP().gsap.timeline({ onComplete: () => { cover.remove(); cover = null } })
    .fromTo(cover, { opacity: 0 }, { opacity: 1, duration: 0.3, ease: 'power1.in' })
    .add(move)
    .to(cover, { opacity: 0, duration: 0.6, ease: 'power1.out' }, '+=0.2')
}

const open = (shot, choice) => {
  // Still pages have no scroll story: go to the text itself.
  if (goTo(reads(shot, choice))) return
  const heading = choice ? null : document.getElementById(`text-${shot}-heading`)
  ;(heading ?? document.getElementById(`text-${shot}`))?.scrollIntoView({ behavior: 'instant' })
}

export const goShot = (shot) => dimmed(() => open(shot, false))

export function visit(way, scrollY = window.scrollY) {
  const { shot, scene } = WAYS[way]
  const from = SCENES.find(({ to }) => clock.T < to) ?? SCENES.at(-1)
  const outside = way === 'TR_P04-C05_to_P11'
  pushOrigin({ sceneId: outside ? 'P04-C05' : from.id, componentId: outside ? 'P04-C05' : from.id, groupId: outside ? 'LCG05' : from.from < shots.IN.from ? 'LCG03' : 'LCG04', pathwayId: way, scrollY })
  if (keyOf(way) >= 0) {
    flyIn(keyOf(way))
    return
  }
  dimmed(() => {
    if (shot) {
      open(shot, way.startsWith('CHOICE_'))
      return
    }
    const trigger = getGSAP().ScrollTrigger.getById(`scene:${scene}`)
    if (trigger) scrollToY(trigger.start + (trigger.end - trigger.start) * 0.15, { immediate: true })
    else document.getElementById(scene)?.scrollIntoView({ behavior: 'instant' })
  })
}

// The visit that is going on, if any: { back } while the visitor is still in the part they opened.
export function currentVisit(onStage) {
  const way = WAYS[peekOrigin()?.pathwayId]
  if (!way) return null
  if (way.scene) {
    const { progress } = getScrollState(way.scene)
    return progress > 0 && progress < 1 ? way : null
  }
  return onStage && clock.T >= shots[way.shot].from && clock.T <= shots[way.until].to ? way : null
}

export function goBack() {
  const origin = popOrigin()
  if (!origin) return
  if (keyOf(origin.pathwayId) >= 0) flyOut(keyOf(origin.pathwayId))
  else dimmed(() => scrollToY(origin.scrollY, { immediate: true }))
}

// Forgets a visit the visitor has scrolled out of.
export function forgetVisit() {
  if (WAYS[peekOrigin()?.pathwayId]) popOrigin()
}
