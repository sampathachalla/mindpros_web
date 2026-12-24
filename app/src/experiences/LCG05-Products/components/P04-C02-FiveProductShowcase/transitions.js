// P04-C02 · Five Product Showcase (LCG05). Transitions, taken from the
// generated registry (previous P04-C03, next P04-C04). Product-to-product
// bridges (TR01–TR04, TR06) are drawn by the shared ProductStage from each
// product's bridge shapes; TR05 belongs to P04-C05.
import { getComponent } from '../../../../core/navigation/SceneManager'

const self = getComponent('P04-C02')

export const transitions = {
  incoming: self?.previous ? [{ from: self.previous, type: 'SEQUENTIAL' }] : [],
  outgoing: self?.next ? [{ to: self.next, type: 'SEQUENTIAL' }] : [],
  // Explore details opens P04-C04 on the same stage and returns here.
  interactive: [{ to: 'P04-C04', trigger: 'Explore details', returnTo: 'P04-C02' }],
  bridges: ['TR01', 'TR02', 'TR03', 'TR04', 'TR06'],
}
