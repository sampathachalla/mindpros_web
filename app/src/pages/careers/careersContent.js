export const TALENT_EMAIL = null
export const TALENT_NETWORK_URL = null
export const PRIVACY_URL = null

export const PLACEHOLDERS = {
  talentEmail: '[PLACEHOLDER: talent email]',
  talentNetworkUrl: '[PLACEHOLDER: talent network URL]',
  privacyUrl: '[PLACEHOLDER: Privacy Policy URL]',
}

export const FORM_ID = 'careers-talent-form'

export const CAREERS_HERO = {
  label: 'CAREERS AT MINDPROS',
  title: 'Do work that has an owner and an outcome.',
  accent: 'and an outcome.',
  body: 'Join a talent network built for professionals who value clear expectations, direct communication, and meaningful technology work across enterprise and government environments.',
  cta: 'Join the talent network',
}

export const CAREERS_CONNECT = {
  label: 'STAY CONNECTED',
  title: 'Stay close to the next right role',
  paragraphs: [
    'MindPROS connects technology professionals with enterprise and government work across delivery, engineering, data, infrastructure, and program leadership.',
    'You can join our talent network at any time, even when no specific role is open.',
  ],
}

export const CAREERS_EXPERTISE = {
  label: 'WHERE YOU CAN CONTRIBUTE',
  title: 'Areas of expertise',
  areas: [
    { id: 'software', index: '01', icon: 'code', title: 'Software + product', tags: ['Engineering', 'UX', 'QA'] },
    { id: 'cloud', index: '02', icon: 'cloud', title: 'Cloud + infrastructure', tags: ['Systems', 'Network', 'Data center'] },
    { id: 'data', index: '03', icon: 'chart', title: 'Data + AI', tags: ['Analytics', 'ML', 'Automation'] },
    { id: 'delivery', index: '04', icon: 'checklist', title: 'Delivery leadership', tags: ['PM', 'BA', 'Scrum', 'PMO'] },
    { id: 'security', index: '05', icon: 'shield', title: 'Cybersecurity', tags: ['Architecture', 'Operations', 'GRC'] },
  ],
}

export const CAREERS_VALUES = {
  label: 'HOW WE WORK',
  title: 'What matters at MindPROS',
  values: [
    { id: 'clarity', index: '01', kicker: 'CLARITY', title: 'Clarity', body: 'Understand the role, client environment, and expected result before the work begins.' },
    { id: 'respect', index: '02', kicker: 'RESPECT', title: 'Respect', body: 'Communicate directly, protect candidate time, and treat every interaction professionally.' },
    { id: 'growth', index: '03', kicker: 'GROWTH', title: 'Growth', body: 'Match assignments to capability while creating room to deepen expertise.' },
    { id: 'accountability', index: '04', kicker: 'ACCOUNTABILITY', title: 'Accountability', body: 'Own the work, surface risk early, and keep commitments visible.' },
  ],
}

export const CAREERS_FORM = {
  label: 'TALENT NETWORK',
  title: 'Tell us about your experience',
  intro: 'Prefer to fill in your details first? Use this form to prepare an email to our talent team. Your resume must be attached manually in your email application.',
  fields: {
    name: 'Full name',
    email: 'Email address',
    area: 'Area of expertise',
    areaPrompt: 'Select expertise',
    resume: 'Resume (PDF, DOC, DOCX; max 5 MB)',
  },
  consentBefore: 'I consent to MindPROS processing the details I choose to email for talent-network consideration, as described in the ',
  consentLink: 'Privacy Policy',
  consentAfter: '. I understand that opening an email draft does not submit my information.',
  submit: 'Draft talent-network email',
}

export const RESUME_EXTENSIONS = ['.pdf', '.doc', '.docx']
export const RESUME_MAX_BYTES = 5 * 1024 * 1024
