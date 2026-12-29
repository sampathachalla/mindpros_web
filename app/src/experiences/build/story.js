// BUILD · LCG01 and LCG02 told as the building of a computer: it starts with the parts
// apart and ends with the computer running. The words are the approved ones, from the
// content.js of each component; the films are the ones the website already has, except
// the first and the last (parts_apart.py and parts_together.py in 3d website module).
import { content as hero } from '../LCG01-Identity/components/P01-C01-Hero/content'
import { content as company } from '../LCG01-Identity/components/P02-C01-CompanyIntroduction/content'
import { content as philosophy } from '../LCG01-Identity/components/P02-C02-OperatingPhilosophy/content'
import { content as delivery } from '../LCG02-Operations/components/P01-C02-ConnectedDeliverySystem/content'
import { content as engagement } from '../LCG02-Operations/components/P03-C03-EngagementModel/content'
import { content as process } from '../LCG02-Operations/components/P01-C06-EngagementProcess/content'
import { content as clients } from '../LCG02-Operations/components/P06-C05-ClientDeliveryCapabilities/content'
import { content as relationship } from '../LCG02-Operations/components/P06-C06-WorkingRelationship/content'

// leads: the first words of each text, which are brighter, blue: the titles are blue
const captions = (blocks, leads = [], blue = false) => blocks.map((block, i) => ({ kind: 'caption', step: i + 1, lead: leads[i], ...block, ...(blue && { blue: block.title }) }))

// start   share of the film (0..1) on which the scene opens
// steps   [screens of scroll, share of the film at its end, part of the step in which the film moves (else MOVE)]:
//         the part moves into place, then the picture rests while the text is read
// blocks  the texts. step: the step it comes in, until: the last step it stays for, late: how far
//         into its step it comes (else LATE), leaves: gone before the panel rises, lead: the first words, which are brighter
//         blue: the words of the title that are blue
// still   share shown with reduced motion
// lights  shares of the film at which something in the text lights up
// covered the panel after it rises over its last picture
// look    where the text stands on a computer: 'upper' left or 'middle' left, clear of the object
//         'tight': with a smaller title, where the object comes close, 'aside': the film moves to the right
// rises   it follows a panel, so it comes up the page instead of taking over the screen
export const SCENES = [
  {
    id: 'P01-C01',
    dir: 'LCG01/P01-C01-PARTS',
    name: 'Hero',
    look: 'middle',
    focal: 0.5,
    start: 0,
    still: 0,
    steps: [[0.8, 0.26], [1.7, 1, 0.75]],
    blocks: [
      { kind: 'hero', step: 0, blue: 'earns its place.', ...hero },
      { kind: 'paragraph', step: 1, late: 0.5, text: hero.paragraph, lead: 'MindPROS brings talent, product engineering, AI, program delivery, and data-center operations together' },
    ],
  },
  {
    id: 'P02-C01',
    dir: 'LCG01/P02-C01',
    name: 'Company introduction',
    part: 'Processor',
    look: 'upper',
    start: 0.565,
    still: 0.84,
    steps: [[0.5, 0.58], [1.3, 0.83, 1], [0.7, 0.94, 0.7]],
    lights: [0.6, 0.645, 0.69, 0.735, 0.78, 0.82], // the six areas of the chip
    blocks: [{ kind: 'company', step: 0, until: 2, blue: 'across the work.', ...company }],
  },
  {
    id: 'P02-C02',
    dir: 'LCG01/P02-C02',
    name: 'Operating philosophy',
    part: 'Socket',
    look: 'upper',
    start: 0.215,
    still: 0.74,
    steps: [[0.7, 0.45], [1.1, 0.75, 0.7]],
    covered: true,
    blocks: [{ kind: 'opening', step: 0, until: 1, eyebrow: philosophy.eyebrow, headline: philosophy.headline, blue: 'people, system, and program.' }],
  },
  {
    id: 'P03-C03',
    dir: 'LCG02/P03-C03',
    name: 'Engagement model',
    part: 'Memory',
    look: 'upper',
    start: 0.15,
    still: 0.95,
    rises: true,
    steps: [[1.2, 0.19], [1, 0.37], [1, 0.645], [1, 0.95]],
    blocks: [
      { kind: 'opening', step: 0, eyebrow: engagement.eyebrow, headline: engagement.headline, blue: 'Connected in delivery.', text: engagement.intro, lead: 'Whether you need a single specialist, a focused engineering team, or coordination across multiple workstreams,' },
      ...captions(engagement.blocks, ['Understand what is blocked,', 'Choose the right expertise,', 'Keep progress, decisions, and handoffs visible'], true),
    ],
  },
  {
    id: 'P01-C06',
    dir: 'LCG02/P01-C06',
    name: 'Engagement process',
    part: 'Cooling',
    look: 'upper',
    start: 0.11,
    still: 0.95,
    steps: [[1.2, 0.13], [1, 0.302], [1, 0.545], [1, 0.735], [1, 0.95]],
    blocks: [
      { kind: 'opening', step: 0, eyebrow: process.eyebrow, headline: process.headline, blue: 'measurable delivery.', text: process.intro, lead: 'Every engagement is shaped around a defined result, a clear owner,' },
      ...captions(process.blocks, ['Align on the business outcome,', 'Select the people, technical approach,', 'Move through defined milestones', 'Measure the result, transfer knowledge,'], true),
    ],
  },
  {
    id: 'P06-C05',
    dir: 'LCG02/P06-C05',
    name: 'Client delivery capabilities',
    part: 'Graphics card',
    look: 'upper',
    start: 0.145,
    still: 0.95,
    steps: [[1.2, 0.17], [1, 0.42], [1, 0.65], [1.1, 0.96, 0.7]],
    blocks: [
      { kind: 'opening', step: 0, eyebrow: clients.eyebrow, headline: clients.headline, blue: 'for complex work.', text: clients.intro, lead: 'Explore how MindPROS supports complex technology initiatives' },
      ...captions(clients.blocks, ['Infrastructure modernization, technical staffing, and program coordination', 'Cloud planning, legacy modernization, implementation,', 'Secure systems integration and data engineering'], true),
    ],
  },
  {
    id: 'P01-C02',
    dir: 'LCG02/P01-C02',
    name: 'Connected delivery system',
    part: 'Motherboard',
    look: 'upper tight aside',
    start: 0.125,
    still: 0.98,
    steps: [[0.8, 0.165], [0.6, 0.325], [0.6, 0.505], [0.6, 0.685], [0.6, 0.87], [0.7, 1]],
    blocks: [{ kind: 'routes', step: 0, until: 5, blue: 'DELIVERY', ...delivery }],
  },
  {
    id: 'P06-C06',
    dir: 'LCG02/P06-C06',
    name: 'Working relationship',
    part: 'Power',
    look: 'upper tight',
    start: 0.26,
    still: 0.62,
    steps: [[1.2, 0.365], [1, 0.62, 0.7]], // stops before the computer is whole: that is the last scene
    blocks: [{ kind: 'opening', step: 0, until: 1, eyebrow: relationship.eyebrow, headline: relationship.headline, blue: 'through operation.', text: relationship.intro, lead: 'Good delivery depends on more than technology.' }],
  },
  {
    id: 'TOGETHER',
    dir: 'LCG02/PARTS-TOGETHER',
    name: 'The computer, complete',
    part: 'Computer',
    look: 'middle',
    focal: 0.5,
    start: 0,
    still: 1,
    covered: true,
    steps: [[2.2, 0.86, 0.95], [1.5, 1, 0.45]], // every part flies to its place, then the light comes on
    blocks: [{ kind: 'opening', step: 1, late: 0.3, leaves: true, headline: hero.headline, blue: 'earns its place.', text: hero.lead, lead: 'Build the team, system, or infrastructure your mission requires', actions: [hero.actions[1]] }],
  },
]

export const PARTS = SCENES.filter(({ part }) => part).map(({ part }) => part)

// The calm panels that rise over a film.
export const PHILOSOPHY = { statement: philosophy.intro, cards: philosophy.blocks }
export const RELATIONSHIP = { cards: relationship.blocks }

const MOVE = 0.5
const LATE = 0.2
const lengthOf = (steps) => steps.reduce((sum, [screens]) => sum + screens, 0)

export const screensOf = ({ steps }) => lengthOf(steps)

// The film's 'pace' (FrameSequencePlayer.jsx): each move starts and stops softly.
export function paceOf({ start, steps }) {
  const total = lengthOf(steps)
  const pace = [[0, start]]
  let at = 0
  let film = start
  for (const [screens, end, move = MOVE] of steps) {
    for (let k = 1; k <= 8; k += 1) {
      const u = k / 8
      pace.push([(at + screens * move * u) / total, film + (end - film) * u * u * (3 - 2 * u)])
    }
    at += screens
    film = end
    if (move < 1) pace.push([at / total, film])
  }
  pace.at(-1)[0] = 1
  return pace
}

// Where a text comes and goes, in screens of scroll from the start of its scene.
export function placeOf({ steps, covered, rises }, { step, until = step, late = LATE, leaves = false }) {
  const from = lengthOf(steps.slice(0, step))
  const last = until === steps.length - 1
  return {
    // A scene that rises shows its first text as soon as it fills the screen.
    from: step === 0 && rises ? 0 : from + steps[step][0] * late,
    to: covered && last && !leaves ? Infinity : lengthOf(steps.slice(0, until + 1)) - (last ? 0.1 : 0),
  }
}

// Share of its scroll at which a scene can be read: where the header leads to.
export function arriveAt(scene) {
  const { from } = placeOf(scene, scene.blocks[0])
  return Math.min(0.9, (from + 0.25) / screensOf(scene))
}
