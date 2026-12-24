// P04-C03 · Solution Categories (LCG05). Transitions, taken from the
// generated registry (previous P04-C01, next P04-C02). The brief's "merge the
// illustrations into the carousel entrance" hand-off is not built yet.
import { getComponent } from '../../../../core/navigation/SceneManager'

const self = getComponent('P04-C03')

export const transitions = {
  incoming: self?.previous ? [{ from: self.previous, type: 'SEQUENTIAL' }] : [],
  outgoing: self?.next ? [{ to: self.next, type: 'SEQUENTIAL' }] : [],
}
