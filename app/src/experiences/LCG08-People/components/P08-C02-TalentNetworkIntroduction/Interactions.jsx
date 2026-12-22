// P08-C02 · Talent Network Introduction (LCG08). Clickable device regions.
// Buttons appear only for pathways whose transition and destination are
// rendered; until then this renders nothing for visitors.
import InteractionLayer from '../../../../core/rendering/InteractionLayer'
import { transitions } from './transitions'

export default function Interactions() {
  return <InteractionLayer pathwayIds={transitions.outgoingInteractive} />
}
