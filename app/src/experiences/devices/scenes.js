// DEVICES · The kinds of scene in LCG03 and LCG04, on the player of LCG01 and LCG02
// (build/BuildScene.jsx, fields: build/story.js). In all of them the object moves first and
// is at rest while its text is read. Times are screens of scroll.
const film = ({ id, group, name, ...rest }) => ({ id, name, dir: `${group}/${id}`, look: 'upper', start: 0, still: 1, ...rest })

// In content.js, *stars* mark the blue words of a title.
const headingOf = ({ label, title, body }, lead) => ({
  kind: 'opening',
  eyebrow: label,
  headline: title.replaceAll('*', ''),
  blue: title.match(/\*(.+)\*/)?.[1],
  text: body,
  lead,
})
const cardOf = ({ label, title, body }, lead) => ({ kind: 'caption', label, title, body, lead, blue: title })

// Opens a component that has a film of its own. text: the share of the scene at which its text comes.
export const introScene = ({ heading, lead, text = 0.1, screens = 2, move = 0.55, ...scene }) => film({
  steps: [[screens, 1, move]],
  blocks: [{ ...headingOf(heading, lead), step: 0, late: text }],
  ...scene,
})

// The first step of a component: its heading over the start of the film, then the step itself.
export const firstScene = ({ heading, headingLead, card, lead, begins = 0.16, ...scene }) => film({
  steps: [[1.2, begins], [1.6, 1, 0.55]],
  blocks: [{ ...headingOf(heading, headingLead), step: 0 }, { ...cardOf(card, lead), step: 1, late: 0.42 }],
  ...scene,
})

// A device comes together from its parts, then rests, complete, while the text of its component is read.
export const buildScene = ({ heading, lead, ...scene }) => film({
  steps: [[2.2, 1, 1], [1, 1, 1]],
  blocks: [{ ...headingOf(heading, lead), step: 1, late: 0 }],
  ...scene,
})

// A device opens into its parts: pictures only.
export const openScene = (scene) => film({ steps: [[2, 1, 0.85]], blocks: [], ...scene })

// One step, one object.
export const stepScene = ({ card, lead, ...scene }) => film({
  steps: [[1.7, 1, 0.5]],
  blocks: [{ ...cardOf(card, lead), step: 0, late: 0.42 }],
  ...scene,
})

// One capability: out of the last key, over the whole keypad, into its own key.
export const keyScene = ({ card, lead, ...scene }) => film({
  steps: [[2.2, 1, 0.64]],
  blocks: [{ ...cardOf(card, lead), step: 0, late: 0.54 }],
  ...scene,
})
