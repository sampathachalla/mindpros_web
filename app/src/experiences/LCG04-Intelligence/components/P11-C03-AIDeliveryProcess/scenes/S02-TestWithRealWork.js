// P11-C03-S02 · Four samples are tested twice.
import { stepScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = stepScene({
  id: 'P11-C03-S02',
  group: 'LCG04',
  name: content.cards[1].title,
  card: content.cards[1],
  lead: 'Use representative inputs and users',
})
