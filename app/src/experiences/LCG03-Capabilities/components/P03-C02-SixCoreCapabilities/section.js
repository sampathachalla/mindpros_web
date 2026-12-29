// P03-C02 · Six core capabilities: its scenes in order, then a card for each.
import { content } from './content'
import { scene as S01 } from './scenes/S01-ITStaffAugmentation'
import { scene as S02 } from './scenes/S02-ProductDevelopment'
import { scene as S03 } from './scenes/S03-AIBotsAndEnabledSystems'
import { scene as S04 } from './scenes/S04-ProjectAndProgramManagement'
import { scene as S05 } from './scenes/S05-DataCenterManagement'
import { scene as S06 } from './scenes/S06-GovernmentContractManagement'

export const section = {
  id: 'P03-C02',
  name: 'Six core capabilities',
  menu: 'Core Capabilities',
  scenes: [S01, S02, S03, S04, S05, S06],
  cards: content.cards,
}
