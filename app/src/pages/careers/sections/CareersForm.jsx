import { useRef, useState } from 'react'
import {
  CAREERS_EXPERTISE,
  CAREERS_FORM,
  FORM_ID,
  PLACEHOLDERS,
  PRIVACY_URL,
  RESUME_EXTENSIONS,
  RESUME_MAX_BYTES,
  TALENT_EMAIL,
} from '../careersContent'
import { ExternalIcon } from '../careersGlyphs'

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
const FIELD_ORDER = ['name', 'email', 'area', 'resume', 'consent']
const EMPTY = { name: '', email: '', area: '', consent: false }

function validate(values, file) {
  const errors = {}
  if (!values.name.trim()) errors.name = 'Enter your full name.'
  if (!EMAIL_PATTERN.test(values.email.trim())) errors.email = 'Enter a valid email address.'
  if (!values.area) errors.area = 'Select an area of expertise.'

  if (!file) {
    errors.resume = 'Choose your resume file.'
  } else {
    const name = file.name.toLowerCase()
    if (!RESUME_EXTENSIONS.some((ext) => name.endsWith(ext))) {
      errors.resume = 'Use a PDF, DOC, or DOCX file.'
    } else if (file.size > RESUME_MAX_BYTES) {
      errors.resume = 'Use a file of 5 MB or less.'
    }
  }

  if (!values.consent) errors.consent = 'Confirm your consent to continue.'
  return errors
}

function buildMailto(values, file) {
  const subject = `Talent network: ${values.area}`
  const body = [
    `Name: ${values.name.trim()}`,
    `Email: ${values.email.trim()}`,
    `Area of expertise: ${values.area}`,
    `Resume: ${file.name}`,
    '',
    'Please attach my resume to this email before sending.',
  ].join('\n')
  return `mailto:${TALENT_EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`
}

function FieldError({ id, message }) {
  if (!message) return null
  return (
    <p id={id} className="careers-field-error">
      {message}
    </p>
  )
}

export default function CareersForm({ Heading }) {
  const { label, title, intro, fields, consentBefore, consentLink, consentAfter, submit } = CAREERS_FORM
  const [values, setValues] = useState(EMPTY)
  const [errors, setErrors] = useState({})
  const [status, setStatus] = useState('')
  const fileRef = useRef(null)
  const fieldRefs = useRef({})

  const setField = (key) => (event) => {
    const value = event.target.type === 'checkbox' ? event.target.checked : event.target.value
    setValues((current) => ({ ...current, [key]: value }))
    if (errors[key]) setErrors((current) => ({ ...current, [key]: undefined }))
  }

  const fieldProps = (key) => ({
    id: `careers-${key}`,
    ref: (node) => {
      fieldRefs.current[key] = node
    },
    'aria-invalid': errors[key] ? 'true' : undefined,
    'aria-describedby': errors[key] ? `careers-${key}-error` : undefined,
  })

  const onSubmit = (event) => {
    event.preventDefault()
    const file = fileRef.current?.files?.[0] ?? null
    const nextErrors = validate(values, file)
    setErrors(nextErrors)

    const firstInvalid = FIELD_ORDER.find((key) => nextErrors[key])
    if (firstInvalid) {
      const count = Object.keys(nextErrors).length
      setStatus(`${count} ${count === 1 ? 'field needs' : 'fields need'} attention.`)
      fieldRefs.current[firstInvalid]?.focus()
      return
    }

    if (!TALENT_EMAIL) {
      setStatus(`The talent team email has not been supplied yet ${PLACEHOLDERS.talentEmail}, so no draft was opened.`)
      return
    }

    setStatus('Opening an email draft. Attach your resume before sending.')
    window.location.href = buildMailto(values, file)
  }

  return (
    <section id={FORM_ID} className="careers-band careers-form-band" aria-labelledby="careers-form-title">
      <div className="careers-form-card careers-reveal">
        <p className="careers-label">{label}</p>
        <Heading id="careers-form-title" className="careers-section-title">
          {title}
        </Heading>
        <p className="careers-form-intro">{intro}</p>

        <form className="careers-form" noValidate onSubmit={onSubmit}>
          <div className="careers-form-row">
            <div className="careers-field">
              <label htmlFor="careers-name">
                {fields.name} <span aria-hidden="true">*</span>
              </label>
              <input
                {...fieldProps('name')}
                type="text"
                name="name"
                autoComplete="name"
                aria-required="true"
                value={values.name}
                onChange={setField('name')}
              />
              <FieldError id="careers-name-error" message={errors.name} />
            </div>
            <div className="careers-field">
              <label htmlFor="careers-email">
                {fields.email} <span aria-hidden="true">*</span>
              </label>
              <input
                {...fieldProps('email')}
                type="email"
                name="email"
                autoComplete="email"
                aria-required="true"
                value={values.email}
                onChange={setField('email')}
              />
              <FieldError id="careers-email-error" message={errors.email} />
            </div>
          </div>

          <div className="careers-field">
            <label htmlFor="careers-area">
              {fields.area} <span aria-hidden="true">*</span>
            </label>
            <select
              {...fieldProps('area')}
              name="area"
              aria-required="true"
              value={values.area}
              onChange={setField('area')}
            >
              <option value="">{fields.areaPrompt}</option>
              {CAREERS_EXPERTISE.areas.map((area) => (
                <option key={area.id} value={area.title}>
                  {area.title}
                </option>
              ))}
            </select>
            <FieldError id="careers-area-error" message={errors.area} />
          </div>

          <div className="careers-field">
            <label htmlFor="careers-resume">
              {fields.resume} <span aria-hidden="true">*</span>
            </label>
            <input
              {...fieldProps('resume')}
              ref={(node) => {
                fieldRefs.current.resume = node
                fileRef.current = node
              }}
              type="file"
              name="resume"
              accept={RESUME_EXTENSIONS.join(',')}
              aria-required="true"
              onChange={() => {
                if (errors.resume) setErrors((current) => ({ ...current, resume: undefined }))
              }}
            />
            <FieldError id="careers-resume-error" message={errors.resume} />
          </div>

          <div className="careers-field careers-consent">
            <input
              {...fieldProps('consent')}
              type="checkbox"
              name="consent"
              aria-required="true"
              checked={values.consent}
              onChange={setField('consent')}
            />
            <label htmlFor="careers-consent">
              {consentBefore}
              {PRIVACY_URL ? (
                <a href={PRIVACY_URL} target="_blank" rel="noopener noreferrer">
                  {consentLink}
                </a>
              ) : (
                <>
                  {consentLink} <span className="careers-placeholder">{PLACEHOLDERS.privacyUrl}</span>
                </>
              )}
              {consentAfter}
            </label>
            <FieldError id="careers-consent-error" message={errors.consent} />
          </div>

          <div className="careers-form-actions">
            <button type="submit" className="careers-btn careers-btn-primary">
              {submit}
              <span className="careers-btn-arrow">
                <ExternalIcon />
              </span>
            </button>
            {TALENT_EMAIL ? null : (
              <p className="careers-placeholder">{PLACEHOLDERS.talentEmail}</p>
            )}
          </div>

          <p className="careers-form-status" role="status" aria-live="polite">
            {status}
          </p>
        </form>
      </div>
    </section>
  )
}
