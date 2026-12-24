// P05-C01 · Government Introduction (LCG07). Transitions, taken from the generated registry.
import { getComponent } from '../../../../core/navigation/SceneManager'

const self = getComponent('P05-C01')

export const transitions = {
  incoming: [
    { from: self?.previous ?? null, via: 'TR_LCG06_to_LCG07', type: 'SEQUENTIAL' },
    { from: 'P07-C02', via: 'TR_P07-C02_to_P05', type: 'DETAIL' },
  ],
  outgoing: self?.next ? [{ to: self.next, type: 'SEQUENTIAL' }] : [],
}
