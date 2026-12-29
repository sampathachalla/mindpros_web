// P07-C02-S03 · A storage unit is changed, and the map with it.
import { stepScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = stepScene({
  id: 'P07-C02-S03',
  group: 'LCG04',
  name: content.cards[2].title,
  card: content.cards[2],
  lead: 'Resilience is built through disciplined records as much as physical infrastructure.',
})
