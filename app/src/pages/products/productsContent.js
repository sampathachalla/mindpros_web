export const CONTACT_TARGET = { pathname: '/', hash: '#section-9' }

export const PRODUCTS_HERO = {
  label: 'MINDPROS PRODUCTS & ACCELERATORS',
  lines: ['Configurable starting points.', 'Built for your workflow.'],
  description:
    'MindPROS presents these offerings as configurable accelerators, not one-size-fits-all software. Modules, integrations, security controls, deployment, and implementation scope are validated during discovery.',
  cta: 'Explore the accelerators',
}

export const PRODUCTS_OVERVIEW = {
  id: 'products-overview',
  label: 'FIVE CONFIGURABLE STARTING POINTS',
  headline: ['Products shaped around ', 'real operations.'],
  description:
    'Choose a starting point, then validate fit, integration, and delivery scope with the MindPROS team.',
  exploreLabel: 'Explore details',
  walkthroughLabel: 'Request walkthrough',
}

export const PRODUCTS = [
  {
    id: 'partner-dashboard',
    code: 'OPS / 01',
    name: 'Partner Dashboard',
    tagline: 'Shared operations, visible',
    summary:
      'A centralized workspace for service queues, schedules, workloads, and operational decisions across partner teams.',
    detail:
      'Centralize partner-facing operational context, coordinate service queues and workloads, and make routine decisions easier to track.',
    about: [
      'Partner Dashboard is a centralized platform designed to help organizations monitor operations, manage resources, and streamline internal workflows. It provides a unified interface for collecting and analyzing information that supports better operational decisions.',
      'The platform enables teams to track schedules, manage service queues, and coordinate tasks efficiently. By providing real-time visibility into activities and workloads, Partner Dashboard helps organizations optimize productivity and improve operational transparency.',
    ],
    logo: 'partner',
  },
  {
    id: 'visitorpros',
    code: 'FAC / 02',
    name: 'visitorPROS',
    tagline: 'A better arrival experience',
    summary:
      'Visitor registration, secure check-in, host notifications, and facility oversight across desktop and mobile environments.',
    detail:
      'Support guest registration, arrival workflows, host notification, and facility visibility, with the specific access model defined during discovery.',
    about: [
      'VisitorPROS is a modern visitor management solution developed by MindPROS to streamline employee and guest check-in processes across organizations. Designed for both desktop and mobile environments, the system provides automated visitor registration, secure access control, and real-time notifications.',
      'The platform enhances the visitor experience while improving workplace security and operational efficiency. Employees receive instant alerts when visitors arrive, enabling faster response times and more organized front-desk management.',
    ],
    logo: 'visitor',
  },
  {
    id: 'ehealthpros',
    code: 'HLT / 03',
    name: 'eHealthPROS',
    tagline: 'Healthcare workflows connected',
    summary:
      'A foundation for patient information, clinical workflows, reporting, and secure access to operational data.',
    detail:
      'Bring relevant patient and operational information into a defined workflow, with integration, privacy, and regulatory controls scoped to the environment.',
    about: [
      'eHealthPROS is an advanced healthcare technology platform designed to support digital transformation within healthcare organizations. The system provides tools for managing patient records, streamlining clinical workflows, and improving the accessibility of medical data.',
      'With a focus on security, compliance, and usability, eHealthPROS helps healthcare providers improve patient care while maintaining strict regulatory standards. The platform integrates modern analytics and reporting capabilities to assist medical teams in making informed decisions.',
    ],
    logo: 'health',
  },
  {
    id: 'edatapros',
    code: 'DAT / 04',
    name: 'eDataPROS',
    tagline: 'Operational data made useful',
    summary:
      'Bring information from multiple systems into dashboards, reports, and decision-ready views.',
    detail:
      'Connect appropriate data sources, define reliable metrics, and present information in reports and dashboards tailored to the users and decisions.',
    about: [
      'eDataPROS is an enterprise data management and analytics platform designed to transform operational data into actionable insights. It allows organizations to collect, organize, and analyze large volumes of information across multiple systems.',
      'The platform delivers interactive dashboards, reporting tools, and data visualization capabilities that support better decision making. By enabling organizations to leverage data effectively, eDataPROS helps improve operational efficiency and strategic planning.',
    ],
    logo: 'data',
  },
  {
    id: 'eschoolpros',
    code: 'EDU / 05',
    name: 'eSchoolPROS',
    tagline: 'One operating layer for education',
    summary:
      'Support student information, academic processes, administrative workflows, and school communication.',
    detail:
      "Connect student, academic, administrative, and communication workflows around the institution's priorities and existing systems.",
    about: [
      'eSchool PROS is a comprehensive digital platform developed to support modern educational institutions. It provides tools for managing student information, academic processes, administrative workflows, and communication between educators and students.',
      'The platform simplifies academic management while improving transparency and collaboration within educational environments. By integrating digital tools into everyday operations, eSchool PROS helps institutions deliver more efficient and effective learning experiences.',
    ],
    logo: 'school',
  },
]

export const SHAPE_SOLUTIONS = {
  label: 'HOW WE SHAPE SOLUTIONS',
  headline: ['More than a ', 'product screen.'],
  description:
    'Keep the original solution themes, but connect them to scoped delivery rather than assuming every capability is available out of the box.',
  themes: [
    {
      id: 'ai',
      title: 'AI-enabled workflows',
      description:
        'Assistants, document workflows, and automation can be evaluated for a specific use case, source set, and human review model.',
    },
    {
      id: 'government',
      title: 'Government digital services',
      description:
        'Plan appropriate integrations, controls, reporting, and delivery processes for public-sector requirements.',
    },
    {
      id: 'enterprise',
      title: 'Enterprise applications',
      description:
        'Connect operational processes, permissions, dashboards, and support into a defined implementation scope.',
    },
  ],
}

export const ACCELERATOR_STORY = {
  label: 'EXPLORE EACH ACCELERATOR',
  headline: ['Start with the workflow. ', 'Define the fit.'],
  aboutLabel: 'About this accelerator',
}

export const AI_CAPABILITY = {
  label: 'AI AS A PRODUCT CAPABILITY',
  headline: ['Build the assistant ', 'around the work.'],
  description:
    'Offer AI bots as focused, governed products: grounded on approved information, connected to defined workflows, measured against a business outcome, and designed with human escalation.',
  cta: 'Explore an AI use case',
  tiles: [
    { id: 'information', label: 'Approved information' },
    { id: 'workflows', label: 'Defined workflows' },
    { id: 'outcomes', label: 'Measurable outcomes' },
    { id: 'oversight', label: 'Human oversight' },
  ],
}

export function productAnchor(productId) {
  return `product-${productId}`
}
