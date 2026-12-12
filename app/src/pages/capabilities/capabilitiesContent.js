// Copy supplied in the Capabilities redesign brief.
// Strings the brief said to preserve but never supplied remain labeled placeholders.

export const CAPABILITIES_HERO = {
  label: 'MINDPROS CAPABILITIES',
  headline: 'One partner from talent to operations.',
  description:
    'Six connected capabilities give clients a simpler route from urgent need to durable result. Every engagement can stand alone or combine into a managed delivery program.',
  cta: 'Explore our capabilities',
}

export const WHAT_WE_DELIVER = {
  label: 'WHAT WE DELIVER',
  heading: 'Six capabilities. One accountable approach.',
  description: '[Placeholder: What We Deliver supporting description]',
}

export const CAPABILITIES = [
  {
    id: 'it-staff-augmentation',
    number: '01',
    title: 'IT staff augmentation',
    category: '[Placeholder: category label]',
    description: '[Placeholder: capability description]',
    bullets: ['[Placeholder: capability bullet]'],
    visual: 'talent',
  },
  {
    id: 'product-development',
    number: '02',
    title: 'Product development',
    category: '[Placeholder: category label]',
    description: '[Placeholder: capability description]',
    bullets: ['[Placeholder: capability bullet]'],
    visual: 'product',
  },
  {
    id: 'ai-bots-enabled-systems',
    number: '03',
    title: 'AI bots and enabled systems',
    category: '[Placeholder: category label]',
    description: '[Placeholder: capability description]',
    bullets: ['[Placeholder: capability bullet]'],
    visual: 'ai',
  },
  {
    id: 'project-program-management',
    number: '04',
    title: 'Project and program management',
    category: '[Placeholder: category label]',
    description: '[Placeholder: capability description]',
    bullets: ['[Placeholder: capability bullet]'],
    visual: 'program',
  },
  {
    id: 'data-center-management',
    number: '05',
    title: 'Data-center management',
    category: '[Placeholder: category label]',
    description: '[Placeholder: capability description]',
    bullets: ['[Placeholder: capability bullet]'],
    visual: 'datacenter',
  },
  {
    id: 'government-contract-management',
    number: '06',
    title: 'State and federal government contract management',
    category: '[Placeholder: category label]',
    description: '[Placeholder: capability description]',
    bullets: ['[Placeholder: capability bullet]'],
    visual: 'government',
  },
]

export const HOW_WE_ENGAGE = {
  label: 'HOW WE ENGAGE',
  heading: 'Flexible by design. Connected in delivery.',
  description:
    'Whether you need a single specialist, a focused engineering team, or coordination across multiple workstreams, MindPROS can align the engagement model to the outcome.',
}

export const ENGAGE_STAGES = [
  {
    id: 'define-constraint',
    number: 'Stage 01',
    title: 'Define the constraint',
    description:
      'Understand what is blocked, why it matters, and the conditions for success.',
  },
  {
    id: 'match-capability',
    number: 'Stage 02',
    title: 'Match the capability',
    description:
      'Choose the right expertise, team structure, and delivery responsibilities.',
  },
  {
    id: 'carry-execution',
    number: 'Stage 03',
    title: 'Carry through execution',
    description:
      'Keep progress, decisions, and handoffs visible through delivery and support.',
  },
]

export const STAGE_COUNT = ENGAGE_STAGES.length
export const CYCLE_BEATS = STAGE_COUNT + 1

export function wrapStage(stageIndex) {
  return ((stageIndex % STAGE_COUNT) + STAGE_COUNT) % STAGE_COUNT
}

export function stageFromProgress(progress) {
  const clamped = Math.max(0, Math.min(1, progress))
  if (clamped <= 0) return 0
  if (clamped >= 1) return 0
  const beat = Math.min(CYCLE_BEATS - 1, Math.floor(clamped * CYCLE_BEATS))
  return beat % STAGE_COUNT
}

export function progressForStage(stageIndex) {
  return (wrapStage(stageIndex) + 0.42) / CYCLE_BEATS
}
