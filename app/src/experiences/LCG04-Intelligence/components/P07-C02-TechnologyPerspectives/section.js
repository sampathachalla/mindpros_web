// P07-C02 · Technology perspectives: its scenes in order, then a card for each.
import { content } from './content'
import { scene as S01 } from './scenes/S01-StartWithAWorkflow'
import { scene as S02 } from './scenes/S02-StaffingAndDeliveryClarity'
import { scene as S03 } from './scenes/S03-DataCenterDocumentation'
import { scene as S04 } from './scenes/S04-GovernmentBeforeAward'

export const section = {
  id: 'P07-C02',
  name: 'Technology perspectives',
  menu: 'Perspectives',
  scenes: [S01, S02, S03, S04],
  cards: content.cards,
}
