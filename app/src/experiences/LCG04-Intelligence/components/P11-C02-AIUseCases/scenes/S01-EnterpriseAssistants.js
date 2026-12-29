// P11-C02-S01 · A box of approved sources, and an answer that names its source.
import { firstScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = firstScene({
  id: 'P11-C02-S01',
  group: 'LCG04',
  name: content.cards[0].title,
  heading: content.heading,
  headingLead: 'The strongest first use case has a known audience,',
  card: content.cards[0],
  lead: 'Help employees locate approved policies, procedures, technical guidance, and operational answers',
  look: 'upper tight',
})
