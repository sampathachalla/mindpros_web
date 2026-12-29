// P03-C02-S01 · A cabinet with one open role, and the specialist that fits it.
import { firstScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = firstScene({
  id: 'P03-C02-S01',
  group: 'LCG03',
  name: content.cards[0].title,
  heading: content.heading,
  headingLead: 'Start with the expertise you need today,',
  card: content.cards[0],
  lead: 'Extend internal teams with specialists matched to the role,',
  look: 'upper tight',
})
