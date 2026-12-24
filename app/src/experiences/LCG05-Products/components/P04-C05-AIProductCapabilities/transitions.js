// P04-C05 · AI Product Capabilities (LCG05). Transitions, taken from the
// generated registry. TR05 (the P04-C02 hand-off into the network), the P11
// branch camera move and the LCG06 exit need rendered camera plates and are
// not built yet.
import { getComponent } from '../../../../core/navigation/SceneManager'

const self = getComponent('P04-C05')

export const transitions = {
  incoming: self?.previous ? [{ from: self.previous, via: 'TR05', type: 'SEQUENTIAL' }] : [],
  outgoing: [{ to: self?.next ?? null, via: 'TR_LCG05_to_LCG06', type: 'SEQUENTIAL' }],
  interactive: [{ linkId: 'P04-C05-I01', to: 'P11-C01', via: 'TR_P04-C05_to_P11', trigger: 'Explore an AI use case', returnTo: 'P04-C05' }],
}

// Explore an AI use case: P11 (LCG04) is not built, so this only announces
// the request with the return context, for the P11 branch to pick up later.
export function exploreAIUseCase() {
  window.dispatchEvent(new CustomEvent('mindpros:ai-use-case', {
    detail: { linkId: 'P04-C05-I01', from: 'P04-C05', transitionId: 'TR_P04-C05_to_P11', returnScrollY: window.scrollY },
  }))
}
