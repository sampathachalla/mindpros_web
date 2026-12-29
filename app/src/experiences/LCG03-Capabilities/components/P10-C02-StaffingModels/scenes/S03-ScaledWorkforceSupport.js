// P10-C02-S03 · Five cabinets light up in turn.
import { stepScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = stepScene({
  id: 'P10-C02-S03',
  group: 'LCG03',
  name: content.cards[2].title,
  card: content.cards[2],
  lead: 'Coordinate multiple roles',
  covered: true,
})
