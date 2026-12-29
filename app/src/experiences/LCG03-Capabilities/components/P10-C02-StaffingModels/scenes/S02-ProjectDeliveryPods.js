// P10-C02-S02 · Four roles become one pod.
import { stepScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = stepScene({
  id: 'P10-C02-S02',
  group: 'LCG03',
  name: content.cards[1].title,
  card: content.cards[1],
  lead: 'Assemble complementary specialists',
})
