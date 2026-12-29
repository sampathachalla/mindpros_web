// P10-C03-S02 · Three candidates are tested, two pass.
import { stepScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = stepScene({
  id: 'P10-C03-S02',
  group: 'LCG03',
  name: content.cards[1].title,
  card: content.cards[1],
  lead: 'Review relevant experience, problem-solving approach, communication, and availability',
})
