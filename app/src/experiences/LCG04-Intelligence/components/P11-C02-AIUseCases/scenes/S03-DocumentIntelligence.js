// P11-C02-S03 · A form is scanned; a person settles one field.
import { stepScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = stepScene({
  id: 'P11-C02-S03',
  group: 'LCG04',
  name: content.cards[2].title,
  card: content.cards[2],
  lead: 'Extract, compare, organize, and review information',
  covered: true,
})
