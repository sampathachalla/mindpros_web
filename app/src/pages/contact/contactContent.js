export const PHONE_DISPLAY = '+1 (410) 775-5999'
export const PHONE_HREF = 'tel:+14107755999'
export const INFO_EMAIL = 'info@mind-pros.com'
export const HR_EMAIL = 'hr@mind-pros.com'

export function mailtoHref(address, { subject, body } = {}) {
  const params = []
  if (subject) params.push(`subject=${encodeURIComponent(subject)}`)
  if (body) params.push(`body=${encodeURIComponent(body)}`)
  return `mailto:${address}${params.length ? `?${params.join('&')}` : ''}`
}

export const CONTACT_HERO = {
  label: 'CONTACT MINDPROS',
  lines: ['Start with the need,', 'not the solution.'],
  description:
    'Share the constraint, requirement, or outcome. MindPROS can respond with the right next step \u2014 whether that is one specialist, a delivery team, an AI use case, or an infrastructure program.',
  cta: 'Find the right contact',
}

export const CONTACT_ROUTES_INTRO = {
  id: 'contact-routes',
  label: 'GET IN TOUCH',
  headline: ['The right conversation ', 'starts here.'],
  description: 'Choose the contact route that best matches your need.',
}

export const CONTACT_ROUTES = [
  {
    id: 'phone',
    label: 'PHONE',
    value: PHONE_DISPLAY,
    description: 'Speak with the MindPROS team',
    href: PHONE_HREF,
  },
  {
    id: 'email',
    label: 'EMAIL',
    value: INFO_EMAIL,
    description: 'General inquiries and project discussions',
    href: mailtoHref(INFO_EMAIL),
  },
  {
    id: 'government',
    label: 'GOVERNMENT',
    value: 'Contract inquiry',
    description: 'Email the team about public-sector requirements',
    href: mailtoHref(INFO_EMAIL, { subject: 'Contract inquiry' }),
  },
  {
    id: 'talent',
    label: 'TALENT',
    value: HR_EMAIL,
    description: 'Career and talent network inquiries',
    href: mailtoHref(HR_EMAIL),
  },
]

export const FIRST_MESSAGE = {
  label: 'A USEFUL FIRST MESSAGE',
  headline: 'Give the team enough to act.',
  description: 'A short, specific note gets to the right person faster. Include:',
  items: [
    'The business or mission outcome',
    'The capability or role you may need',
    'Timing, location, and engagement model',
    'Constraints such as security, procurement, or technology',
  ],
  panel: {
    label: 'READY WHEN YOU ARE',
    headline: "Tell us what you're working toward.",
    description: 'Use a guided email draft to share the essentials. You can edit everything before sending.',
    cta: 'Draft an inquiry',
  },
}

export const INQUIRY_FORM = {
  id: 'contact-inquiry',
  label: 'SEND AN INQUIRY',
  headline: ['Tell us about your ', 'requirements.'],
  descriptionBefore:
    "Share a few details and we'll help route your inquiry to the right team. You can also call ",
  note: 'Submitting this form opens your email app with the details filled in. Review the draft and press Send to deliver your message.',
  submit: 'Prepare email inquiry',
  disclaimer: 'Your message is not sent automatically.',
  servicePlaceholder: 'Select a service (optional)',
  services: [
    'Staff augmentation',
    'Product development',
    'AI systems',
    'Project management',
    'Data centers',
    'Government contract management',
  ],
  fields: {
    name: { label: 'Full name', placeholder: 'Your full name' },
    email: { label: 'Email address', placeholder: 'you@company.com' },
    phone: { label: 'Phone number', placeholder: 'Optional' },
    service: { label: 'Service required' },
    message: {
      label: 'Message',
      placeholder: 'Describe your needs, timeline, and any important constraints.',
    },
  },
}

export const OFFICES = [
  { id: 'baltimore', name: 'Baltimore HQ', detail: '21 Governors Ct, Suite 180', lat: 39.29, lon: -76.61, hq: true },
  { id: 'baton-rouge', name: 'Baton Rouge', detail: '301 N Main St', lat: 30.45, lon: -91.19 },
  { id: 'columbia', name: 'Columbia, SC', detail: '1501 Main St, Suite 501', lat: 34.0, lon: -81.03 },
  { id: 'toronto', name: 'Toronto', detail: 'Canada Office', lat: 43.65, lon: -79.38 },
  { id: 'quebec', name: 'Quebec City', detail: 'Canada Office', lat: 46.81, lon: -71.21 },
]

export const OFFICES_HEADING = 'Office locations'
