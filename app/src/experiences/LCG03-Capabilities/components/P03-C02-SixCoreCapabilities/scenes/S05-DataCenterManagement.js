// P03-C02-S05 · Two cabinets keep running when one power feed fails.
import { keyScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = keyScene({
  id: 'P03-C02-S05',
  group: 'LCG03',
  name: content.cards[4].title,
  card: content.cards[4],
  lead: 'Plan, deploy, maintain, and improve',
})
