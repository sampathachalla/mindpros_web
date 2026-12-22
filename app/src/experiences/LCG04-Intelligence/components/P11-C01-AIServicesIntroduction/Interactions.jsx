// P11-C01 · AI Services Introduction (LCG04). Clickable device regions.
// Buttons appear only for pathways whose transition and destination are
// rendered; until then this renders nothing for visitors.
import InteractionLayer from '../../../../core/rendering/InteractionLayer'
import { transitions } from './transitions'

export default function Interactions() {
  return <InteractionLayer pathwayIds={transitions.outgoingInteractive} />
}
