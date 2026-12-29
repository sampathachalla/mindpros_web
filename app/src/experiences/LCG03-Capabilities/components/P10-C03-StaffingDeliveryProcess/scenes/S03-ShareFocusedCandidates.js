// P10-C03-S03 · Two candidates, each with a short profile.
import { stepScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = stepScene({
  id: 'P10-C03-S03',
  group: 'LCG03',
  name: content.cards[2].title,
  card: content.cards[2],
  lead: 'Provide concise, decision-ready profiles',
})
