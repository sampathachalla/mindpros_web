// P07-C02-S02 · A consultant waits until the role is clear.
import { stepScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = stepScene({
  id: 'P07-C02-S02',
  group: 'LCG04',
  name: content.cards[1].title,
  card: content.cards[1],
  lead: 'A strong consultant cannot compensate for an undefined mandate.',
})
