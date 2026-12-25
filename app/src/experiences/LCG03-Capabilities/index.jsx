// LCG03 + LCG04 · Inside the Codex Micro and the DGX Spark: both groups, in story
// order, on one stage. It starts on the last picture of PC-EXIT.
import { intelligence } from '../LCG04-Intelligence'
import * as Introduction from './components/P03-C01-CapabilitiesIntroduction'
import * as SixCapabilities from './components/P03-C02-SixCoreCapabilities'
import * as StaffingIntroduction from './components/P10-C01-StaffingIntroduction'
import * as StaffingModels from './components/P10-C02-StaffingModels'
import * as StaffingProcess from './components/P10-C03-StaffingDeliveryProcess'
import InteriorStage from './InteriorStage'
import * as ToSpark from './transitions/TR_LCG03_to_LCG04'

const GROUPS = [
  { id: 'LCG03', anchor: 'section-2', land: 1.6, name: 'Capabilities and staffing', scenes: [Introduction, SixCapabilities, StaffingIntroduction, StaffingModels, StaffingProcess, ToSpark] },
  intelligence,
]

export default function LCG03Capabilities() {
  return <InteriorStage groups={GROUPS} next='[data-lcg-id="LCG05"]' />
}
