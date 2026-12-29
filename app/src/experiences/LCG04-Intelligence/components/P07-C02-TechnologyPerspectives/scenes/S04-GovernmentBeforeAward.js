// P07-C02-S04 · Four plans in one file before the award.
import { stepScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = stepScene({
  id: 'P07-C02-S04',
  group: 'LCG04',
  name: content.cards[3].title,
  card: content.cards[3],
  lead: 'Capture, staffing, compliance, and technical planning should operate as one workstream.',
  covered: true,
})
