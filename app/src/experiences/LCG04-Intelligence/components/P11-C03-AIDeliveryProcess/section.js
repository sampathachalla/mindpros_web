// P11-C03 · AI delivery process: its scenes in order.
import { scene as S01 } from './scenes/S01-DefineTheDecision'
import { scene as S02 } from './scenes/S02-TestWithRealWork'
import { scene as S03 } from './scenes/S03-ConnectTheWorkflow'
import { scene as S04 } from './scenes/S04-MeasureAndImprove'

export const section = {
  id: 'P11-C03',
  name: 'AI delivery process',
  menu: 'AI Delivery',
  scenes: [S01, S02, S03, S04],
}
