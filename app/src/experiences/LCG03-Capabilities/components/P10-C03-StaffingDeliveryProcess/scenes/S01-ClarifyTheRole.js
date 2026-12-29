// P10-C03-S01 · An open role beside the screen that describes it.
import { firstScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = firstScene({
  id: 'P10-C03-S01',
  group: 'LCG03',
  name: content.cards[0].title,
  heading: content.heading,
  headingLead: 'Four clear steps help your team make informed decisions',
  card: content.cards[0],
  lead: 'Document the mission,',
  rises: true,
  look: 'upper tight',
})
