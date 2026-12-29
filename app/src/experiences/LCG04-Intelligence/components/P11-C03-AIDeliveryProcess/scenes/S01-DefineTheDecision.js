// P11-C03-S01 · The five parts of a decision.
import { firstScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = firstScene({
  id: 'P11-C03-S01',
  group: 'LCG04',
  name: content.cards[0].title,
  heading: content.heading,
  headingLead: 'AI delivery includes source boundaries, access controls, evaluation criteria,',
  card: content.cards[0],
  lead: 'Name the user, task, source material, risk,',
  rises: true,
  look: 'upper tight',
})
