// P04-C01 · Products Introduction (LCG05). Transitions, taken from the
// generated registry. The camera entry TR_LCG04_to_LCG05 (desk monitor click
// or scroll from P11-C03) needs the rendered camera plate and is not built yet.
import { getComponent } from '../../../../core/navigation/SceneManager'

const self = getComponent('P04-C01')

export const transitions = {
  incoming: [{ from: self?.previous ?? null, via: 'TR_LCG04_to_LCG05', type: 'SEQUENTIAL' }],
  outgoing: self?.next ? [{ to: self.next, type: 'SEQUENTIAL' }] : [],
  // Explore the accelerators and the five miniatures go straight to P04-C02.
  shortcuts: [{ to: 'P04-C02', trigger: 'Explore the accelerators' }],
}
