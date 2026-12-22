// P03-C02 · Six Core Capabilities (LCG03). Clickable device regions.
// Buttons appear only for pathways whose transition and destination are
// rendered; until then this renders nothing for visitors.
import InteractionLayer from '../../../../core/rendering/InteractionLayer'
import { transitions } from './transitions'

export default function Interactions() {
  return <InteractionLayer pathwayIds={transitions.outgoingInteractive} />
}
