// LCG09 · the five offices of the pin map, in the order they rise. The full
// addresses are the ones of the site footer.
import { headquarters, otherAddresses } from '../../../config/offices'

export const offices = [
  { name: 'Baltimore HQ', line: '21 Governors Ct, Suite 180', at: 17, side: 'right' },
  { name: 'Baton Rouge', line: '301 N Main St', at: 18, side: 'left' },
  { name: 'Columbia, SC', line: '1501 Main St, Suite 501', at: 19, side: 'right' },
  { name: 'Toronto', line: 'Canada Office', at: 20, side: 'left' },
  { name: 'Quebec City', line: 'Canada Office', at: 21, side: 'right' },
].map((office, i) => ({ ...office, address: i === 0 ? headquarters : otherAddresses[i - 1] }))
