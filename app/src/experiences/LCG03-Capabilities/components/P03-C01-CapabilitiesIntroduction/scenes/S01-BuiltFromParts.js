// P03-C01-S01 · The Codex Micro comes together from its parts, then the heading.
// Not on the page yet: its film has no website videos. To use it, import it in section.js in place of S01-Introduction.
import { buildScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = buildScene({
  id: 'P03-C01-S01',
  group: 'LCG03',
  name: 'Capabilities introduction',
  heading: content.heading,
  lead: 'Six connected capabilities give clients a simpler route from urgent need to durable result.',
  rises: true,
})
