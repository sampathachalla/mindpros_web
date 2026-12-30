// BUILD · LCG01 and LCG02 told as the building of a computer: it starts with the parts
// apart and ends with the computer running. The words are the approved ones, from the
// content.js of each component. All scenes play one film, one after the other (FILM).
import { content as hero } from '../LCG01-Identity/components/P01-C01-Hero/content'
import { content as company } from '../LCG01-Identity/components/P02-C01-CompanyIntroduction/content'
import { content as philosophy } from '../LCG01-Identity/components/P02-C02-OperatingPhilosophy/content'
import { content as delivery } from '../LCG02-Operations/components/P01-C02-ConnectedDeliverySystem/content'
import { content as engagement } from '../LCG02-Operations/components/P03-C03-EngagementModel/content'
import { content as process } from '../LCG02-Operations/components/P01-C06-EngagementProcess/content'
import { content as clients } from '../LCG02-Operations/components/P06-C05-ClientDeliveryCapabilities/content'
import { content as relationship } from '../LCG02-Operations/components/P06-C06-WorkingRelationship/content'

// leads: the first words of each text, which are brighter, blue: the titles are blue
const captions = (blocks, leads = [], blue = false) => blocks.map((block, i) => ({ kind: 'caption', step: i + 1, lead: leads[i], leaves: true, ...block, ...(blue && { blue: block.title }) }))

// start   share of the film (0..1) on which the scene opens
// steps   [screens of scroll, share of the film at its end]: one swipe plays one step (swipe.js), then the page
//         rests while the text is read. A step without a text is played together with the next one
//         third, optional: screens before the end of the step at which its picture is reached (else REST or LAST)
// blocks  the texts. step: the step it comes in, until: the last step it stays for, late: how far
//         into its step it comes (else LATE), leaves: gone before the panel rises, lead: the first words, which are brighter
//         blue: the words of the title that are blue
// still   share shown with reduced motion
// lights  shares of the film at which something in the text lights up
// covered what follows comes over its last picture: the next scene or the panel. It does not go to black
// look    where the text stands on a computer: 'upper' left or 'middle' left, clear of the object
//         'tight': with a smaller title, where the object comes close, 'aside': the film moves to the right
//         'sides': the object in the middle, the title left of it, the text right of it (LCG01, films from centered.py)
// middle  [where the object is in the picture (0..1 from the left), size]: computers move the film so the object is in
//         the middle. slides: it moves there while the film plays
// rises   it follows a panel, so it comes up the page instead of taking over the screen
// continues   it starts on the preceding film's last frame, without fading in.
// blends      with continues: the preceding film's last picture dissolves into its first one
// pictures    numbered pictures, no video
// stops       the page rests at the end of every step, also without a text

// The film: LCG01/blend/LCG01_LCG02_one_film_v002.blend, every second frame (LCG01/scripts/viewport_film.py).
// It only builds, and each scene opens on the picture on which the scene before it ends.
const at = (frame) => frame / 1270 // share of the film at a frame of the Blender timeline
const FILM = { dir: 'LCG01/P01-C01-FILM', look: 'sides', focal: 0.5, middle: [0.5, 0.9], continues: true, covered: true, pictures: true }

export const SCENES = [
  {
    id: 'P01-C01',
    ...FILM,
    name: 'Hero',
    start: at(28), // the floor of the case stands, its walls come
    still: at(74),
    steps: [[1.8, at(88)]], // the case is whole, the motherboard comes
    blocks: [{ kind: 'hero', step: 0, leaves: true, blue: 'earns its place.', ...hero }],
  },
  {
    id: 'P01-C01-EXPANSION',
    ...FILM,
    name: 'Processor expansion',
    start: at(88),
    still: at(125),
    steps: [[1.4, at(130)]], // the motherboard goes in: near, then from far
    blocks: [
      { kind: 'paragraph', step: 0, leaves: true, late: 0.5, text: hero.paragraph, lead: 'MindPROS brings talent, product engineering, AI, program delivery, and data-center operations together' },
    ],
  },
  {
    id: 'P02-C01',
    ...FILM,
    name: 'Company introduction',
    start: at(130),
    still: at(200),
    steps: [[1.6, at(182)], [1.6, at(232)]], // the processor comes, the socket opens while the six areas light up
    lights: [188, 195, 202, 209, 216, 223].map(at), // the six areas
    blocks: [{ kind: 'company', step: 0, until: 1, leaves: true, late: 0.45, blue: 'across the work.', ...company }],
  },
  {
    id: 'P02-C02',
    ...FILM,
    name: 'Operating philosophy',
    start: at(232),
    still: at(332),
    steps: [[1.2, at(262)], [1.2, at(300)], [1, at(332)], [1, at(358)]], // over the open socket, in, locked, from far
    blocks: [
      { kind: 'opening', step: 0, late: 0.35, eyebrow: philosophy.eyebrow, headline: philosophy.headline, blue: 'people, system, and program.', text: philosophy.intro, lead: 'Technology work often crosses organizational boundaries.' },
      { kind: 'growing', step: 1, until: 3, leaves: true, from: 1, late: 0, items: captions(philosophy.blocks, ['Translate the request into a shared outcome,', 'Apply an individual specialist, an integrated team, or a managed program', 'Carry context from planning into implementation,']) },
    ],
  },
  {
    id: 'P03-C03',
    ...FILM,
    name: 'Engagement model',
    start: at(358),
    still: at(424),
    steps: [[1.2, at(372)], [1, at(388)], [1, at(424)], [1, at(450)]], // the first memory, in, the second one, from far
    blocks: [
      { kind: 'opening', step: 0, eyebrow: engagement.eyebrow, headline: engagement.headline, blue: 'Connected in delivery.', text: engagement.intro, lead: 'Whether you need a single specialist, a focused engineering team, or coordination across multiple workstreams,' },
      ...captions(engagement.blocks, ['Understand what is blocked,', 'Choose the right expertise,', 'Keep progress, decisions, and handoffs visible'], true),
    ],
  },
  {
    id: 'P01-C06',
    ...FILM,
    name: 'Engagement process',
    start: at(450),
    still: at(577),
    steps: [[1.2, at(478)], [1, at(502)], [1, at(518)], [1, at(537)], [1.2, at(577)]], // the cooler, in, the radiator from far and near, the hoses
    blocks: [
      { kind: 'opening', step: 0, eyebrow: process.eyebrow, headline: process.headline, blue: 'measurable delivery.', text: process.intro, lead: 'Every engagement is shaped around a defined result, a clear owner,' },
      { kind: 'growing', step: 1, until: 4, leaves: true, from: 1, late: 0, items: captions(process.blocks, ['Align on the business outcome,', 'Select the people, technical approach,', 'Move through defined milestones', 'Measure the result, transfer knowledge,']) },
    ],
  },
  {
    id: 'P06-C05',
    ...FILM,
    name: 'Client delivery capabilities',
    start: at(577),
    still: at(722),
    steps: [[1.4, at(622)], [1.4, at(680)], [1.2, at(722)], [1, at(755)]], // the parts of the graphics card, whole, in, from far
    blocks: [
      { kind: 'opening', step: 0, eyebrow: clients.eyebrow, headline: clients.headline, blue: 'for complex work.', text: clients.intro, lead: 'Explore how MindPROS supports complex technology initiatives' },
      ...captions(clients.blocks, ['Infrastructure modernization, technical staffing, and program coordination', 'Cloud planning, legacy modernization, implementation,', 'Secure systems integration and data engineering'], true),
    ],
  },
  {
    id: 'P01-C02',
    ...FILM,
    name: 'Connected delivery system',
    start: at(755),
    still: at(842),
    steps: [[1, at(790)], [1.2, at(842)], [1.8, at(933)], [1, at(961)], [1, at(989)], [1, at(1006)]], // the cables; circling the case: power supply, fan, side, screen
    blocks: [{ kind: 'routes', step: 0, until: 5, leaves: true, blue: 'DELIVERY', ...delivery }],
  },
  {
    id: 'P06-C06',
    ...FILM,
    name: 'Working relationship',
    start: at(1006),
    still: at(1048),
    steps: [[1.6, at(1048)]], // the glass closes the case
    blocks: [{ kind: 'opening', step: 0, leaves: true, eyebrow: relationship.eyebrow, headline: relationship.headline, blue: 'through operation.', text: relationship.intro, lead: 'Good delivery depends on more than technology.' }],
  },
  {
    id: 'TOGETHER',
    ...FILM,
    name: 'The computer, complete',
    start: at(1048),
    still: 1,
    stops: true,
    steps: [[2.8, at(1165)], [1.8, at(1235)], [1.3, 1]], // one full turn while the lights come on, near: it runs, from far
    blocks: [{ kind: 'opening', step: 2, late: 0.3, leaves: true, headline: hero.headline, blue: 'earns its place.', text: hero.lead, lead: 'Build the team, system, or infrastructure your mission requires', actions: [hero.actions[1]] }],
  },
]

// The calm panel that rises over the last film.
export const RELATIONSHIP = { cards: relationship.blocks }

const REST = 0.25 // screens before the end of a step at which the page rests: its text is still whole
const LAST = 0.35 // the same for the last step, before the film goes to black
const LATE = 0.2
const AFTER = 0.08 // share of the last step's move that is kept for the next swipe, so the film answers at once
const lengthOf = (steps) => steps.reduce((sum, [screens]) => sum + screens, 0)

export const screensOf = ({ steps }) => lengthOf(steps)

// Share of the scene's scroll at which the page rests in a step.
const restAt = (steps, i) => (lengthOf(steps.slice(0, i + 1)) - (steps[i][2] ?? (i === steps.length - 1 ? LAST : REST))) / lengthOf(steps)

// The resting places of a scene: every step in which a text can be read. The page opens on the first one.
export const restsOf = (scene) => (scene === SCENES[0] ? [0] : []).concat(scene.steps
  .map((_, i) => i)
  .filter((i) => scene.stops || scene.blocks.some(({ step, until = step }) => step <= i && i <= until))
  .map((i) => restAt(scene.steps, i)))

// The film's 'pace' (FrameSequencePlayer.jsx): even from one resting place to the next; the swipe
// itself starts and stops softly.
export const paceOf = ({ start, steps }) => {
  const end = steps.at(-1)[1]
  const rest = end - (end - (steps.at(-2)?.[1] ?? start)) * AFTER
  return [[0, start], ...steps.map(([, share], i) => [restAt(steps, i), i === steps.length - 1 ? rest : share]), [1, end]]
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
export const arriveAt = (scene) => restsOf(scene)[0] ?? 0.5
