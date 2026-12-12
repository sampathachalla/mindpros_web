export const PERSPECTIVES_ID = 'insights-perspectives'
export const PERSPECTIVES_TITLE_ID = 'insights-perspectives-title'

const CAPABILITIES_SECTION = { pathname: '/', hash: '#section-2' }
const GOVERNMENT_SECTION = { pathname: '/', hash: '#section-3' }

// Heading ids already rendered by the capabilities page.
const AI_ANCHOR = { pathname: '/', hash: '#ai-bots-enabled-systems-title' }
const STAFFING_ANCHOR = { pathname: '/', hash: '#it-staff-augmentation-title' }

export const INSIGHTS_HERO = {
  label: 'MindPros / Technology insights',
  title: 'Practical thinking for complex technology work.',
  body: 'Short perspectives for leaders building teams, modernizing operations, introducing AI, and delivering technology in regulated environments.',
  action: 'Explore the perspectives',
  words: [
    { text: 'Practical', accent: false },
    { text: 'thinking', accent: false },
    { text: 'for', accent: false },
    { text: 'complex', accent: true },
    { text: 'technology', accent: true },
    { text: 'work.', accent: true },
  ],
}

export const PERSPECTIVES_INTRO = {
  label: 'Four practical perspectives',
  title: 'Clarity before complexity.',
  body: 'Focused principles for making technology programs more useful, accountable, and resilient.',
}

export const PERSPECTIVES = [
  {
    id: 'insights-ai',
    index: '01',
    kicker: 'AI and automation',
    title: 'Start AI with a workflow, not a model',
    body: 'Successful AI programs begin with a specific decision, task, or service journey. Define the approved information, the action a user needs to take, and the point where a person must review or intervene.',
    points: [
      'Choose a bounded, high-friction use case',
      'Measure accuracy, adoption, cycle time, and escalation',
      'Assign ownership and controls before scaling',
    ],
    linkLabel: 'Explore AI services',
    to: AI_ANCHOR,
  },
  {
    id: 'insights-staffing',
    index: '02',
    kicker: 'Staff augmentation',
    title: 'Staff augmentation works best with delivery clarity',
    body: 'A strong consultant cannot compensate for an undefined mandate. Better outcomes come from pairing each role with a named owner, decision rights, a visible backlog, and a clear definition of done.',
    points: [
      'Describe outcomes, not only tools',
      'Clarify the team and operating environment',
      'Set a 30-day access checkpoint',
    ],
    linkLabel: 'Explore staffing services',
    to: STAFFING_ANCHOR,
  },
  {
    id: 'insights-datacenter',
    index: '03',
    kicker: 'Data-center operations',
    title: 'Modern data-center operations depend on documentation',
    body: 'Resilience is built through disciplined records as much as physical infrastructure. Current diagrams, change history, support ownership, and recovery procedures reduce risk when systems or teams change.',
    points: [
      'Keep rack, power, network, and dependency maps current',
      'Tie every change to an owner and rollback plan',
      'Test operational recovery, not only technical failover',
    ],
    linkLabel: 'Explore capabilities',
    to: CAPABILITIES_SECTION,
  },
  {
    id: 'insights-government',
    index: '04',
    kicker: 'Government delivery',
    title: 'Government delivery begins before award',
    body: 'Capture, staffing, compliance, and technical planning should operate as one workstream. Early alignment between the proposal promise and the delivery model helps protect schedule, performance, and trust after award.',
    points: [
      'Translate requirements into accountable work packages',
      'Validate labor and partner assumptions early',
      'Build reporting obligations into the delivery cadence',
    ],
    linkLabel: 'Explore government services',
    to: GOVERNMENT_SECTION,
  },
]
