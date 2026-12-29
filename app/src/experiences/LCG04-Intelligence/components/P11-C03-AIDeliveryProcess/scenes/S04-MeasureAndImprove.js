// P11-C03-S04 · A health screen with sample data.
import { stepScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = stepScene({
  id: 'P11-C03-S04',
  group: 'LCG04',
  name: content.cards[3].title,
  card: content.cards[3],
  lead: 'Monitor accuracy, adoption, exceptions,',
})
