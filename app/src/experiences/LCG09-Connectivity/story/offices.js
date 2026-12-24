// LCG09 · the office labels. The globe scene knows where the offices are on
// screen and moves these elements; the overlay registers them.
import { headquarters, otherAddresses } from '../../../config/offices'
import { story } from './clock'

export const offices = story.offices.map((office, i) => ({ ...office, address: i === 0 ? headquarters : otherAddresses[i - 1], label: { current: null }, line: { current: null } }))
