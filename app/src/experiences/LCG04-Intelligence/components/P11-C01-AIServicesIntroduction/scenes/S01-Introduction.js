// P11-C01-S01 · Policy, request and form go into the AI server; the screen shows the result.
import { introScene } from '../../../../devices/scenes'
import { content } from '../content'

export const scene = introScene({
  id: 'P11-C01-S01',
  group: 'LCG04',
  name: 'AI services introduction',
  heading: content.heading,
  lead: 'MindPROS designs assistants, automation, and AI-enabled applications',
  rises: true,
})
