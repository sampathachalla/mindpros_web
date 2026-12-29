// P07-C01-S01 · The DGX Spark comes together from its parts, then the heading.
// Not on the page yet: its film has no website videos. To use it, import it in section.js in place of S01-Introduction.
import { buildScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = buildScene({
  id: 'P07-C01-S01',
  group: 'LCG04',
  name: 'Insights introduction',
  heading: content.heading,
  lead: 'Short perspectives for leaders building teams, modernizing operations, introducing AI,',
  look: 'upper tight',
})
