// P11-C02 · AI use cases: its scenes in order, then a card for each.
import { content } from './content'
import { scene as S01 } from './scenes/S01-EnterpriseAssistants'
import { scene as S02 } from './scenes/S02-ServiceAutomation'
import { scene as S03 } from './scenes/S03-DocumentIntelligence'

export const section = {
  id: 'P11-C02',
  name: 'AI use cases',
  menu: 'AI Use Cases',
  scenes: [S01, S02, S03],
  cards: content.cards,
}
