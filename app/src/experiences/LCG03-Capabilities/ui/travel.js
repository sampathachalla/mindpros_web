// LCG03 + LCG04 · direct ways through the story: the links between components
// and the capabilities on the overviews.
import { getGSAP, prefersReducedMotion } from '../../../core/animation/GSAPController'
import { scrollToY } from '../../../core/scrolling/LenisProvider'
import { goTo, play, story } from '../story/clock'
import { HOLD, HOPS, KEYS } from '../story/keys'

const { shots } = story
const at = (shot, seconds) => shots[shot].from + seconds

// way id -> the shot or scene it opens.
const WAYS = {
  'TR_P03-C02_to_P10': { shot: '03' },
  'TR_P03-C02_to_P11': { shot: '08' },
  'TR_P07-C02_to_P11': { shot: '08' },
  'TR_P07-C02_to_P10': { shot: '03' },
  'TR_P07-C02_to_P03': { shot: '01' },
  'TR_P07-C02_to_P05': { scene: 'P05-C01' },
  'TR_P04-C05_to_P11': { shot: '08' },
}
for (const { shot } of KEYS) WAYS[`CHOICE_${shot}`] = { shot }

// Story time at which the text of a shot can be read. First shots open with their component heading.
const HEADED = new Set(['02A', '04A', '05A', '07A', '09A', '10A'])
const reads = (shot, choice) => at(shot, (shots[shot].enter ?? 0) + (choice && HEADED.has(shot) ? 4 : 1.3))

// The six keys: the camera flies in from the overview.
const keyOf = (way) => KEYS.findIndex(({ shot }) => way === `CHOICE_${shot}`)
function flyIn(i) {
  const over = i ? HOPS[i - 1].from + HOLD : 8.8
  if (goTo(over)) play(over, reads(KEYS[i].shot, true))
  else open(KEYS[i].shot, true) // still pages: go to the text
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

export function visit(way) {
  const { shot, scene } = WAYS[way]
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
