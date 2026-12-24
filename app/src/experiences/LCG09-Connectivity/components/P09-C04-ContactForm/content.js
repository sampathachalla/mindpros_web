// P09-C04 · the form. Text word for word from LCG09.md section 8.
import { FIRST_FIELD } from '../../story/form'

export const title = 'Tell us about your requirements'
export const submit = 'Prepare inquiry' // placeholder label, waits for the owner
export const INQUIRY_EMAIL = 'info@mind-pros.com'

// The list of services has not been supplied. The field appears as soon as it has entries.
export const SERVICES = []

export const fields = [
  { id: FIRST_FIELD, name: 'name', label: 'Full name', autoComplete: 'name', required: true },
  { id: 'lcg09-email', name: 'email', label: 'Email', type: 'email', autoComplete: 'email', required: true },
  { id: 'lcg09-phone', name: 'phone', label: 'Phone number', type: 'tel', autoComplete: 'tel' },
  ...(SERVICES.length ? [{ id: 'lcg09-service', name: 'service', label: 'Service', options: SERVICES }] : []),
  { id: 'lcg09-message', name: 'message', label: 'Message', long: true, required: true },
]

// New lines, wait for the owner's approval: development server only.
export const endings = { drafted: 'Your message is ready to send.', passed: 'Your move.' }

// The answers become an email draft in the visitor's own mail program.
export function draftLink(answers) {
  const lines = fields.filter(({ name }) => answers.get(name)?.trim()).map(({ name, label, long }) => `${long ? '\n' : ''}${label}: ${long ? '\n' : ''}${answers.get(name).trim()}`)
  return `mailto:${INQUIRY_EMAIL}?subject=${encodeURIComponent(`Inquiry from ${answers.get('name').trim()}`)}&body=${encodeURIComponent(lines.join('\n').replace(/\r?\n/g, '\r\n'))}`
}
