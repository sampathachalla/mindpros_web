// P07-C02-S01 · The workflow first, then the AI chip.
import { firstScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = firstScene({
  id: 'P07-C02-S01',
  group: 'LCG04',
  name: content.cards[0].title,
  heading: content.heading,
  headingLead: 'Focused principles',
  card: content.cards[0],
  lead: 'Successful AI programs begin with a specific decision, task, or service journey.',
})
