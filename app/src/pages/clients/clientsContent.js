export const CHAPTER_COUNT = 5

export const CONTACT_TARGET = { pathname: '/', hash: '#section-9' }

export const CLIENT_LOGO_WALL = {
  id: 'clients-logo-wall',
  listId: 'clients-logo-list',
  label: 'Trusted by organizations',
  title: 'Experience across enterprise and public-sector environments.',
  accent: 'public-sector environments.',
  note: 'Logos shown reflect client and delivery relationships presented on the existing MindPROS website.',
  listLink: 'View the full client list',
}

export const CLIENT_CHAPTERS = [
  {
    id: 'clients-establish',
    label: 'Clients and operating environments',
    title: 'Trusted across complex operating environments.',
    accent: 'complex operating environments.',
    body: 'MindPROS works with organizations across government, healthcare, financial services, and enterprise technology — bringing the people, delivery discipline, and systems expertise each engagement requires.',
    layout: 'establish',
  },
  {
    id: 'clients-industries',
    label: 'Where we work',
    title: 'Industries we support',
    body: 'Different operating environments require different capabilities. We align people, engineering, and program delivery with the work.',
    layout: 'split',
    columns: 2,
    items: [
      {
        id: 'government',
        title: 'Government',
        body: 'Supporting federal, state, and local public-sector organizations with technology staffing, infrastructure, delivery coordination, and contract support.',
      },
      {
        id: 'healthcare',
        title: 'Healthcare',
        body: 'Engineering, integration, and data capabilities for regulated environments where security, reliability, and careful execution matter.',
      },
      {
        id: 'financial-services',
        title: 'Financial Services',
        body: 'Specialized engineering, technology teams, and data-platform support for complex financial operations and enterprise requirements.',
      },
      {
        id: 'enterprise-technology',
        title: 'Enterprise Technology',
        body: 'Cloud infrastructure, modern software, and cross-functional delivery support for technology, manufacturing, and other enterprises.',
      },
    ],
  },
  {
    id: 'clients-context',
    label: 'Delivery context',
    title: 'Built for the environment around the work.',
    layout: 'grid',
    columns: 3,
    items: [
      {
        id: 'public-sector',
        index: '01',
        kicker: 'Government',
        title: 'Public-sector missions',
        body: 'Technology staffing, delivery coordination, infrastructure, and contract support for federal, state, and local environments.',
      },
      {
        id: 'regulated',
        index: '02',
        kicker: 'Healthcare',
        title: 'Regulated operations',
        body: 'Engineering and data capabilities for organizations where security, reliability, and careful execution matter.',
      },
      {
        id: 'scaled',
        index: '03',
        kicker: 'Enterprise',
        title: 'Scaled technology teams',
        body: 'Specialized talent and delivery support for financial services, technology, manufacturing, and other complex enterprises.',
      },
    ],
  },
  {
    id: 'clients-capabilities',
    label: 'How we support clients',
    title: 'Delivery capabilities for complex work.',
    note: 'The original success-story themes are retained below as capability descriptions until individual client outcomes are approved for publication.',
    layout: 'grid',
    columns: 3,
    items: [
      {
        id: 'infrastructure',
        title: 'Government Infrastructure Modernization',
        body: 'Infrastructure modernization, technical staffing, and program coordination designed around public-sector requirements, security, and operational continuity.',
      },
      {
        id: 'cloud',
        title: 'Enterprise Cloud Transformation',
        body: 'Cloud planning, legacy modernization, implementation, and ongoing operational support for enterprise technology environments.',
      },
      {
        id: 'platform',
        title: 'Healthcare Platform Integration',
        body: 'Secure systems integration and data engineering approaches aligned to healthcare interoperability and privacy requirements.',
      },
    ],
  },
  {
    id: 'clients-relationship',
    label: 'The working relationship',
    title: 'A partner from requirement through operation.',
    body: 'Good delivery depends on more than technology. MindPROS focuses on shared expectations, clear ownership, and continuity between the people doing the work and the teams responsible for the outcome.',
    action: 'Contact',
    layout: 'split',
    columns: 1,
    items: [
      {
        id: 'expectations',
        title: 'Clear expectations',
        body: 'Agree on scope, outcomes, and responsibilities early.',
      },
      {
        id: 'delivery',
        title: 'Integrated delivery',
        body: 'Connect specialists, engineering teams, and program leadership.',
      },
      {
        id: 'continuity',
        title: 'Operational continuity',
        body: 'Plan for handover, support, and long-term maintainability.',
      },
    ],
  },
]

export function chapterFromProgress(progress) {
  if (progress <= 0) return 0
  if (progress >= 1) return CHAPTER_COUNT - 1
  return Math.min(CHAPTER_COUNT - 1, Math.floor(progress * CHAPTER_COUNT))
}

export function progressForChapter(chapterIndex) {
  const clamped = Math.max(0, Math.min(CHAPTER_COUNT - 1, chapterIndex))
  return (clamped + 0.42) / CHAPTER_COUNT
}
