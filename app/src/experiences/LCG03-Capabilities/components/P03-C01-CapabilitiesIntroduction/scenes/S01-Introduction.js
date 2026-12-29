// P03-C01-S01 · The keypad on the desk; at the end the camera goes into the first key.
import { introScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = introScene({
  id: 'P03-C01-S01',
  group: 'LCG03',
  name: 'Capabilities introduction',
  heading: content.heading,
  lead: 'Six connected capabilities give clients a simpler route from urgent need to durable result.',
  steps: [[1.7, 0.8, 0.6], [0.5, 1, 1]], // the text leaves before the camera goes into the key
  rises: true,
})
