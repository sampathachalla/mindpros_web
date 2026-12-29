// P07-C01-S01 · Across the desk to the DGX Spark, through its mesh, to the four subjects.
import { introScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = introScene({
  id: 'P07-C01-S01',
  group: 'LCG04',
  name: 'Insights introduction',
  heading: content.heading,
  lead: 'Short perspectives for leaders building teams, modernizing operations, introducing AI,',
  screens: 2.4,
  move: 0.68,
  text: 0.52, // once the camera is inside
  look: 'upper tight',
})
