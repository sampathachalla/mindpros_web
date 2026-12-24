// LCG05 · Products. One canonical record per product: both original block IDs,
// all public copy (word for word from LCG05.md, owner-supplied, not yet
// approved for visitors), the call-to-action target, theme, art and miniature.
// P04-C02 shows the summary; P04-C04 shows the "About this accelerator" text.
import { AN01 } from './art/an01-partner'
import { AN02 } from './art/an02-visitor'
import { AN03 } from './art/an03-health'
import { AN04 } from './art/an04-data'
import { AN05 } from './art/an05-school'

export const SECTION = {
  eyebrow: 'FIVE CONFIGURABLE STARTING POINTS',
  headline: 'Products shaped around real operations.',
  lead: 'Choose a starting point, then validate fit, integration, and delivery scope with the MindPROS team.',
}

export const PRODUCTS = [
  {
    id: 'partner-dashboard',
    blocks: ['P04-C02-B01', 'P04-C04-B01'],
    code: 'OPS / 01',
    name: 'Partner Dashboard',
    tagline: 'Shared operations, visible',
    summary: 'A centralized workspace for service queues, schedules, workloads, and operational decisions across partner teams.',
    detail: [
      'Centralize partner-facing operational context, coordinate service queues and workloads, and make routine decisions easier to track.',
      'Partner Dashboard is a centralized platform designed to help organizations monitor operations, manage resources, and streamline internal workflows. It provides a unified interface for collecting and analyzing information that supports better operational decisions.',
      'The platform enables teams to track schedules, manage service queues, and coordinate tasks efficiently. By providing real-time visibility into activities and workloads, Partner Dashboard helps organizations optimize productivity and improve operational transparency.',
    ],
    art: AN01,
  },
  {
    id: 'visitorpros',
    blocks: ['P04-C02-B02', 'P04-C04-B02'],
    code: 'FAC / 02',
    name: 'visitorPROS',
    tagline: 'A better arrival experience',
    summary: 'Visitor registration, secure check-in, host notifications, and facility oversight across desktop and mobile environments.',
    detail: [
      'Support guest registration, arrival workflows, host notification, and facility visibility, with the specific access model defined during discovery.',
      'VisitorPROS is a modern visitor management solution developed by MindPROS to streamline employee and guest check-in processes across organizations. Designed for both desktop and mobile environments, the system provides automated visitor registration, secure access control, and real-time notifications.',
      'The platform enhances the visitor experience while improving workplace security and operational efficiency. Employees receive instant alerts when visitors arrive, enabling faster response times and more organized front-desk management.',
    ],
    art: AN02,
  },
  {
    id: 'ehealthpros',
    blocks: ['P04-C02-B03', 'P04-C04-B03'],
    code: 'HLT / 03',
    name: 'eHealthPROS',
    tagline: 'Healthcare workflows connected',
    summary: 'A foundation for patient information, clinical workflows, reporting, and secure access to operational data.',
    detail: [
      'Bring relevant patient and operational information into a defined workflow, with integration, privacy, and regulatory controls scoped to the environment.',
      'eHealthPROS is an advanced healthcare technology platform designed to support digital transformation within healthcare organizations. The system provides tools for managing patient records, streamlining clinical workflows, and improving the accessibility of medical data.',
      'With a focus on security, compliance, and usability, eHealthPROS helps healthcare providers improve patient care while maintaining strict regulatory standards. The platform integrates modern analytics and reporting capabilities to assist medical teams in making informed decisions.',
    ],
    art: AN03,
  },
  {
    id: 'edatapros',
    blocks: ['P04-C02-B04', 'P04-C04-B04'],
    code: 'DAT / 04',
    name: 'eDataPROS',
    tagline: 'Operational data made useful',
    summary: 'Bring information from multiple systems into dashboards, reports, and decision-ready views.',
    detail: [
      'Connect appropriate data sources, define reliable metrics, and present information in reports and dashboards tailored to the users and decisions.',
      'eDataPROS is an enterprise data management and analytics platform designed to transform operational data into actionable insights. It allows organizations to collect, organize, and analyze large volumes of information across multiple systems.',
      'The platform delivers interactive dashboards, reporting tools, and data visualization capabilities that support better decision making. By enabling organizations to leverage data effectively, eDataPROS helps improve operational efficiency and strategic planning.',
    ],
    art: AN04,
  },
  {
    id: 'eschoolpros',
    blocks: ['P04-C02-B05', 'P04-C04-B05'],
    code: 'EDU / 05',
    name: 'eSchoolPROS',
    tagline: 'One operating layer for education',
    summary: 'Support student information, academic processes, administrative workflows, and school communication.',
    detail: [
      'Connect student, academic, administrative, and communication workflows around the institution’s priorities and existing systems.',
      'eSchoolPROS is a comprehensive digital platform developed to support modern educational institutions. It provides tools for managing student information, academic processes, administrative workflows, and communication between educators and students.',
      'The platform simplifies academic management while improving transparency and collaboration within educational environments. By integrating digital tools into everyday operations, eSchoolPROS helps institutions deliver more efficient and effective learning experiences.',
    ],
    art: AN05,
  },
]

// "Request walkthrough" has no destination yet (no inquiry page exists). The
// hook below is the integration point: it announces the product and never
// pretends a request was sent.
export function requestWalkthrough(product) {
  window.dispatchEvent(new CustomEvent('mindpros:walkthrough', { detail: { productId: product.id, productName: product.name } }))
}
