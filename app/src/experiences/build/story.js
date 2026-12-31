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

// leads: the first words of each text, which are brighter
const captions = (blocks, leads = []) => blocks.map((block, i) => ({ lead: leads[i], ...block }))

// start   share of the film (0..1) on which the scene opens
// steps   [screens of scroll, share of the film at its end]: one swipe plays one step (swipe.js), then the page
//         rests while the text is read. A step without a text is played together with the next one
//         third, optional: screens before the end of the step at which its picture is reached (else REST or LAST)
// blocks  the texts. step: the step it comes in, until: the last step it stays for, late: how far
//         into its step it comes (else LATE), leaves: gone before the panel rises, lead: the first words, which are brighter
//         blue: the words of the title that are blue
//         on: the step in which each part of the text comes, if later than the text itself. Parts stay until the text goes
// arrives the step the header leads to (else the first one)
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
// inside      it plays in the container under the header, over the frozen desk: OPENING's last picture, and where it closes RETURN's first one
// opens       with inside: the container comes in at the start of this scene. closes: it goes over into RETURN at the end
// stops       the page rests at the end of every step, also without a text

// The film: LCG01/blend/LCG01_LCG02_one_film_v002.blend, every second frame (LCG01/scripts/viewport_film.py).
// It only builds, and each scene opens on the picture on which the scene before it ends.
const at = (frame) => frame / 1270 // share of the film at a frame of the Blender timeline
const FILM = { dir: 'LCG01/P01-C01-FILM', look: 'sides', focal: 0.5, middle: [0.5, 0.9], continues: true, covered: true, pictures: true, inside: true }

const REST = 0.25 // screens before the end of a step at which the page rests: its text is still whole

// The desk before the first text: LCG00/blend/LCG00_desk_parts_v003.blend, frames 2 to 950, every second one.
// It fills the screen and has no text. It stops while the computer's parts float; the scenes of the computer play in a
// container over that picture; then RETURN puts the finished computer on the table.
const desk = (frame) => (frame - 2) / 948
export const OPENING = {
  id: 'LCG00-DESK',
  dir: 'LCG00/DESK-FILM',
  name: 'The desk',
  focal: 0.5,
  covered: true,
  pictures: true,
  stops: true,
  start: 0,
  still: desk(508),
  steps: [[REST, 0], [1.2, desk(130)], [3.4, desk(388)], [2.2, desk(508)], [1.4, desk(572)]], // the page rests where it opens; floating, sorted in the air, on the table, the computer's first parts just float up from it
  blocks: [],
}
// LCG00/blend/LCG00_pc_placing_v002.blend: one shot from the last picture of the computer's film to the computer on the desk.
export const RETURN = {
  id: 'LCG00-RETURN',
  dir: 'LCG00/PLACING-FILM',
  name: 'The computer on the desk',
  focal: 0.5,
  continues: true,
  covered: true, // the page ends on its last picture
  pictures: true,
  stops: true,
  start: 0, // what the computer's film ends on
  still: 1,
  steps: [[4, 1]], // the room lights up around it, over to its place and down on the table
  blocks: [],
}

// Every step is a stage of the script: a part of the computer moves, its text comes, and the page rests.
export const SCENES = [
  {
    id: 'P01-C01',
    ...FILM,
    continues: false,
    opens: true,
    name: 'Hero',
    start: at(22),
    still: at(74),
    steps: [[1.8, at(22)], [1.3, at(62)], [1, at(74)]], // the container comes with the floor, then the title; walls, roof
    blocks: [{ kind: 'hero', step: 0, until: 2, late: 0.55, leaves: true, blue: 'earns its place.', ...hero }],
  },
  {
    id: 'P01-C01-EXPANSION',
    ...FILM,
    name: 'One accountable partner',
    start: at(74),
    still: at(125),
    steps: [[1.1, at(100)], [0.9, at(114)], [1, at(130)]], // the motherboard comes, sits, from far
    blocks: [
      { kind: 'support', step: 0, until: 2, leaves: true, point: hero.lead, text: hero.paragraph, lead: 'MindPROS brings talent, product engineering, AI, program delivery, and data-center operations together', actions: hero.actions, on: { text: 1, actions: 2 } },
    ],
  },
  {
    id: 'P02-C01',
    ...FILM,
    name: 'Company introduction',
    start: at(130),
    still: at(200),
    arrives: 2,
    steps: [[0.9, at(150)], [1.1, at(185)], [1.4, at(232)]], // near, the processor comes, the socket opens
    lights: [196, 201, 206, 211, 216, 221].map(at), // the six areas
    blocks: [{ kind: 'opening', step: 0, until: 2, leaves: true, blue: 'across the work.', ...company, on: { title: 1, text: 2 } }],
  },
  {
    id: 'P02-C02',
    ...FILM,
    name: 'Operating philosophy',
    start: at(232),
    still: at(332),
    steps: [[1, at(262)], [0.9, at(284)], [0.9, at(300)], [1, at(332)], [1, at(358)]], // beside the socket, over it, in, locked, from far
    blocks: [
      { kind: 'opening', step: 0, eyebrow: philosophy.eyebrow, headline: philosophy.headline, blue: 'people, system, and program.', text: philosophy.intro, lead: 'Technology work often crosses organizational boundaries.' },
      { kind: 'growing', step: 1, until: 4, leaves: true, late: 0, items: captions(philosophy.blocks, ['Translate the request into a shared outcome,', 'Apply an individual specialist, an integrated team, or a managed program', 'Carry context from planning into implementation,']) },
    ],
  },
  {
    id: 'P03-C03',
    ...FILM,
    name: 'Engagement model',
    start: at(358),
    still: at(424),
    steps: [[0.9, at(368)], [0.8, at(376)], [0.8, at(388)], [1, at(424)], [1, at(450)]], // near, the first memory comes, in, the second one in, from far
    blocks: [
      { kind: 'opening', step: 0, eyebrow: engagement.eyebrow, headline: engagement.headline, blue: 'Connected in delivery.', text: engagement.intro, lead: 'Whether you need a single specialist, a focused engineering team, or coordination across multiple workstreams,' },
      { kind: 'growing', step: 1, until: 4, leaves: true, late: 0, items: captions(engagement.blocks.map((block, i) => ({ label: `0${i + 1}`, ...block })), ['Understand what is blocked,', 'Choose the right expertise,', 'Keep progress, decisions, and handoffs visible']) },
    ],
  },
  {
    id: 'P01-C06',
    ...FILM,
    name: 'Engagement process',
    start: at(450),
    still: at(577),
    steps: [[0.9, at(468)], [0.8, at(480)], [0.9, at(504)], [1, at(537)], [1.1, at(577)], [0.8, at(596)]], // the pump comes, over the processor, on it, the radiator, the hoses, from far
    blocks: [
      { kind: 'opening', step: 0, eyebrow: process.eyebrow, headline: process.headline, blue: 'measurable delivery.', text: process.intro, lead: 'Every engagement is shaped around a defined result, a clear owner,' },
      { kind: 'growing', step: 1, until: 5, leaves: true, late: 0, items: captions(process.blocks, ['Align on the business outcome,', 'Select the people, technical approach,', 'Move through defined milestones', 'Measure the result, transfer knowledge,']), line: process.blocks.map(({ label }) => label.split(' / ')[1]).join(' \u2192 ') },
    ],
  },
  {
    id: 'P06-C05',
    ...FILM,
    name: 'Client delivery capabilities',
    start: at(596),
    still: at(722),
    steps: [[1, at(622)], [0.8, at(638)], [0.8, at(652)], [0.8, at(666)], [0.8, at(680)], [1.8, at(755)]], // the card in layers, they close in four steps, in and from far
    blocks: [
      { kind: 'opening', step: 0, eyebrow: clients.eyebrow, headline: clients.headline, blue: 'for complex work.' },
      { kind: 'growing', step: 1, until: 5, leaves: true, late: 0, items: captions(clients.blocks, ['Infrastructure modernization, technical staffing, and program coordination', 'Cloud planning, legacy modernization, implementation,', 'Secure systems integration and data engineering']) },
    ],
  },
  {
    id: 'P01-C02',
    ...FILM,
    name: 'Connected delivery system',
    start: at(755),
    still: at(842),
    steps: [[1.8, at(842)], [1.4, at(905)], [1, at(933)], [1, at(961)], [1, at(989)], [0.8, at(1004)], [0.8, at(1008)]], // the cables, circling; power supply, fan, side, screen; all
    blocks: [
      { kind: 'opening', step: 0, until: 1, eyebrow: delivery.section, headline: delivery.title, blue: 'DELIVERY', partner: { label: delivery.subtitle, name: 'MindPROS' }, on: { partner: 1 } },
      { kind: 'around', step: 2, until: 6, leaves: true, late: 0, ...delivery },
    ],
  },
  {
    id: 'P06-C06',
    ...FILM,
    name: 'Working relationship',
    start: at(1008),
    still: at(1048),
    arrives: 2,
    steps: [[0.8, at(1020)], [1, at(1046)], [0.8, at(1048)]], // the glass comes, closes, the whole computer, still dark
    blocks: [{ kind: 'opening', step: 0, until: 2, leaves: true, eyebrow: relationship.eyebrow, headline: relationship.headline, blue: 'through operation.', text: relationship.intro, lead: 'Good delivery depends on more than technology.', on: { title: 1, text: 2 } }],
  },
  {
    id: 'TOGETHER',
    ...FILM,
    name: 'The computer, complete',
    covered: false,
    closes: true, // then RETURN
    start: at(1048),
    still: 1,
    steps: [[0.8, at(1056)], [2.6, at(1165)], [1.8, at(1235)], [1.2, at(1268)], [1, 1], [0.6, 1]], // starts to turn, lights and fans during the turn, near: it runs, from far, rest, over into RETURN
    blocks: [
      { kind: 'growing', step: 0, until: 3, late: 0, items: captions(relationship.blocks, ['Agree on scope, outcomes,', 'Connect specialists, engineering teams,', 'Plan for handover, support,']) },
      { kind: 'opening', step: 4, headline: relationship.headline, blue: 'through operation.' },
    ],
  },
]

const LAST = 0.35 // the same for the last step, before the film goes to black
const LATE = 0.2
const AFTER = 0.08 // share of the last step's move that is kept for the next swipe, so the film answers at once
const lengthOf = (steps) => steps.reduce((sum, [screens]) => sum + screens, 0)

export const screensOf = ({ steps }) => lengthOf(steps)

// Share of the scene's scroll at which the page rests in a step.
const restAt = (steps, i) => (lengthOf(steps.slice(0, i + 1)) - (steps[i][2] ?? (i === steps.length - 1 ? LAST : REST))) / lengthOf(steps)

// The resting places of a scene: every step in which a text can be read. The page opens on the first one.
export const restsOf = (scene) => scene.steps
  .map((_, i) => i)
  .filter((i) => scene.stops || scene.blocks.some(({ step, until = step }) => step <= i && i <= until))
  .map((i) => restAt(scene.steps, i))

// The film's 'pace' (FrameSequencePlayer.jsx): even from one resting place to the next; the swipe
// itself starts and stops softly.
export const paceOf = ({ start, steps }) => {
  const end = steps.at(-1)[1]
  const rest = end - (end - (steps.at(-2)?.[1] ?? start)) * AFTER
  const rests = steps.map(([, share], i) => [restAt(steps, i), i === steps.length - 1 ? rest : share])
  return [[0, start], ...rests.filter(([place]) => place > 0), [1, end]]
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
export const arriveAt = (scene) => restsOf(scene)[scene.arrives ?? 0] ?? 0.5
