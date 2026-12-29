// P03-C02-S06 · A contract gets its four checks and its seal.
import { keyScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = keyScene({
  id: 'P03-C02-S06',
  group: 'LCG03',
  name: content.cards[5].title,
  card: content.cards[5],
  lead: 'Support agency missions as a technology vendor',
  covered: true,
})
