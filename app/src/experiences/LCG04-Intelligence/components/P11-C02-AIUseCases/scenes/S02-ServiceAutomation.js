// P11-C02-S02 · Tickets go into three trays; a person approves.
import { stepScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = stepScene({
  id: 'P11-C02-S02',
  group: 'LCG04',
  name: content.cards[1].title,
  card: content.cards[1],
  lead: 'Classify requests, summarize context, prepare responses, route work,',
})
