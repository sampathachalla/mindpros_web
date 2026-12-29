// DEVICES · Where the header and the links lead to in LCG03 and LCG04.
import { arriveAt } from '../build/story'
import { group as LCG03 } from '../LCG03-Capabilities/group'
import { group as LCG04 } from '../LCG04-Intelligence/group'

export const GROUPS = [LCG03, LCG04]

const stopOf = ({ id, menu, scenes: [scene] }, group) => ({ scene: scene.id, arrive: arriveAt(scene), label: menu, part: id, group: group.id })
export const DEVICE_STOPS = GROUPS.flatMap((group) => group.sections.map((section) => stopOf(section, group)))

// The links between components. TR_P07-C02_to_P05 (government) is not here: that section is not on this page.
const WAYS = {
  'TR_P03-C02_to_P10': 'P10-C01',
  'TR_P03-C02_to_P11': 'P11-C01',
  'TR_P07-C02_to_P11': 'P11-C01',
  'TR_P07-C02_to_P10': 'P10-C01',
  'TR_P07-C02_to_P03': 'P03-C01',
}
export const stopFor = (way) => DEVICE_STOPS.find(({ part }) => part === WAYS[way])
