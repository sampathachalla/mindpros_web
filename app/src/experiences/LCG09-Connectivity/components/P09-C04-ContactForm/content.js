// P09-C04 · the form. Text word for word from LCG09.md section 7.
import { FIRST_FIELD } from '../../story/form'

export const INQUIRY_EMAIL = 'info@mind-pros.com'
export const eyebrow = 'SEND AN INQUIRY'
export const title = 'Tell us about your requirements.'
export const intro = ['Share a few details and we’ll help route your inquiry to the right team. You can also call ', ' or email ', '.'] // the phone number and the address stand between the parts
export const phone = { text: '+1 (410) 775-5999', href: 'tel:+14107755999' }
export const how = 'Submitting this form opens your email app with the details filled in. Review the draft and press Send to deliver your message.'
export const review = 'Review the draft and press Send to deliver your message.'
export const submit = 'Prepare email inquiry →'
export const note = 'Your message is not sent automatically.'

// The list of services has not been supplied. The field appears as soon as it has entries.
export const SERVICES = []

export const fields = [
  { id: FIRST_FIELD, name: 'name', label: 'Full name', placeholder: 'Your full name', autoComplete: 'name', required: true },
  { id: 'lcg09-email', name: 'email', label: 'Email address', placeholder: 'you@company.com', type: 'email', autoComplete: 'email', required: true },
  { id: 'lcg09-phone', name: 'phone', label: 'Phone number', placeholder: 'Optional', type: 'tel', autoComplete: 'tel' },
  ...(SERVICES.length ? [{ id: 'lcg09-service', name: 'service', label: 'Service required', none: 'Select a service (optional)', options: SERVICES }] : []),
  { id: 'lcg09-message', name: 'message', label: 'Message', placeholder: 'Describe your needs, timeline, and any important constraints', long: true, required: true },
]

// The answers become an email draft in the visitor's own mail program.
export function draftLink(answers) {
  const lines = fields.filter(({ name }) => answers.get(name)?.trim()).map(({ name, label, long }) => `${long ? '\n' : ''}${label}: ${long ? '\n' : ''}${answers.get(name).trim()}`)
  return `mailto:${INQUIRY_EMAIL}?subject=${encodeURIComponent(`Inquiry from ${answers.get('name').trim()}`)}&body=${encodeURIComponent(lines.join('\n').replace(/\r?\n/g, '\r\n'))}`
}
