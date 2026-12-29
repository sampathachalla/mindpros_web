// P11-C03-S03 · Cables to three systems, one of them locked.
import { stepScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = stepScene({
  id: 'P11-C03-S03',
  group: 'LCG04',
  name: content.cards[2].title,
  card: content.cards[2],
  lead: 'Link approved systems, permissions, escalation,',
})
