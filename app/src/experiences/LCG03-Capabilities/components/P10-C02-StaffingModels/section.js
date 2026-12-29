// P10-C02 · Staffing models: its scenes in order, then a card for each.
import { content } from './content'
import { scene as S01 } from './scenes/S01-SpecializedConsultants'
import { scene as S02 } from './scenes/S02-ProjectDeliveryPods'
import { scene as S03 } from './scenes/S03-ScaledWorkforceSupport'

export const section = {
  id: 'P10-C02',
  name: 'Staffing models',
  menu: 'Staffing Models',
  scenes: [S01, S02, S03],
  cards: content.cards,
}
