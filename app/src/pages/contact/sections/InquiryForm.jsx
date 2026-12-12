import { useId, useRef, useState } from 'react'
import { ArrowIcon, KineticText, useHeadingTags } from '../../products/sections/shared'
import { useReveal } from '../../products/useProductsMotion'
import {
  INFO_EMAIL,
  INQUIRY_FORM,
  PHONE_DISPLAY,
  PHONE_HREF,
  mailtoHref,
} from '../contactContent'
import ContactIcon from './ContactIcon'

const EMPTY = { name: '', email: '', phone: '', service: '', message: '' }
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

function validate(values) {
  const errors = {}
  if (!values.name.trim()) errors.name = 'Enter your full name.'
  if (!values.email.trim()) errors.email = 'Enter your email address.'
  else if (!EMAIL_PATTERN.test(values.email.trim())) errors.email = 'Enter a valid email address.'
  if (!values.message.trim()) errors.message = 'Enter a message.'
  return errors
}

function buildBody(values) {
  const { fields } = INQUIRY_FORM
  return [
    `${fields.name.label}: ${values.name.trim()}`,
    `${fields.email.label}: ${values.email.trim()}`,
    values.phone.trim() ? `${fields.phone.label}: ${values.phone.trim()}` : null,
    values.service ? `${fields.service.label}: ${values.service}` : null,
    '',
    values.message.trim(),
  ]
    .filter((line) => line !== null)
    .join('\n')
}

function Field({ id, name, label, required, error, children }) {
  return (
    <div className={`cf-field cf-field-${name}`}>
      <label htmlFor={id} className="cf-label">
        {required ? <span className="cf-required" aria-hidden="true">* </span> : null}
        {label}
        {required ? <span className="sr-only"> (required)</span> : null}
      </label>
      {children}
      {error ? (
        <p id={`${id}-error`} className="cf-error">
          {error}
        </p>
      ) : null}
    </div>
  )
}

export default function InquiryForm() {
  const { SectionTag } = useHeadingTags()
  const formId = useId()
  const rootRef = useRef(null)
  const { revealed, reducedMotion } = useReveal(rootRef, { threshold: 0.15 })
  const [values, setValues] = useState(EMPTY)
  const [errors, setErrors] = useState({})
  const [prepared, setPrepared] = useState(false)
  const { fields } = INQUIRY_FORM

  const ids = {
    name: `${formId}-name`,
    email: `${formId}-email`,
    phone: `${formId}-phone`,
    service: `${formId}-service`,
    message: `${formId}-message`,
  }

  const onChange = (event) => {
    const { name, value } = event.target
    setValues((current) => ({ ...current, [name]: value }))
    if (errors[name]) setErrors((current) => ({ ...current, [name]: undefined }))
    setPrepared(false)
  }

  const onSubmit = (event) => {
    event.preventDefault()
    const nextErrors = validate(values)
    setErrors(nextErrors)
    const firstInvalid = Object.keys(nextErrors)[0]
    if (firstInvalid) {
      document.getElementById(ids[firstInvalid])?.focus()
      return
    }

    const subject = values.service
      ? `Inquiry: ${values.service}`
      : `Inquiry from ${values.name.trim()}`
    window.location.href = mailtoHref(INFO_EMAIL, { subject, body: buildBody(values) })
    setPrepared(true)
  }

  const describedBy = (name) => (errors[name] ? `${ids[name]}-error` : undefined)

  return (
    <section
      ref={rootRef}
      id={INQUIRY_FORM.id}
      className="cf-root"
      aria-labelledby="contact-inquiry-title"
      data-revealed={revealed ? 'true' : 'false'}
      data-motion={reducedMotion ? 'reduced' : 'ready'}
    >
      <div className="cf-copy">
        <p className="pk-eyebrow">{INQUIRY_FORM.label}</p>
        <SectionTag id="contact-inquiry-title" className="cf-title">
          <KineticText parts={INQUIRY_FORM.headline} accentIndex={-1} />
        </SectionTag>
        <p className="cf-description">
          {INQUIRY_FORM.descriptionBefore}
          <a href={PHONE_HREF}>{PHONE_DISPLAY}</a>
          {' or email '}
          <a href={mailtoHref(INFO_EMAIL)}>{INFO_EMAIL}</a>.
        </p>
        <p className="cf-note">
          <ContactIcon name="note" className="cf-note-icon" />
          <span>{INQUIRY_FORM.note}</span>
        </p>
      </div>

      <form className="cf-form" noValidate onSubmit={onSubmit}>
        <Field id={ids.name} name="name" label={fields.name.label} required error={errors.name}>
          <input
            id={ids.name}
            name="name"
            type="text"
            autoComplete="name"
            required
            className="cf-input"
            placeholder={fields.name.placeholder}
            value={values.name}
            onChange={onChange}
            aria-invalid={errors.name ? 'true' : undefined}
            aria-describedby={describedBy('name')}
          />
        </Field>

        <Field id={ids.email} name="email" label={fields.email.label} required error={errors.email}>
          <input
            id={ids.email}
            name="email"
            type="email"
            autoComplete="email"
            required
            className="cf-input"
            placeholder={fields.email.placeholder}
            value={values.email}
            onChange={onChange}
            aria-invalid={errors.email ? 'true' : undefined}
            aria-describedby={describedBy('email')}
          />
        </Field>

        <Field id={ids.phone} name="phone" label={fields.phone.label}>
          <input
            id={ids.phone}
            name="phone"
            type="tel"
            autoComplete="tel"
            className="cf-input"
            placeholder={fields.phone.placeholder}
            value={values.phone}
            onChange={onChange}
          />
        </Field>

        <Field id={ids.service} name="service" label={fields.service.label}>
          <select
            id={ids.service}
            name="service"
            className="cf-input cf-select"
            value={values.service}
            onChange={onChange}
          >
            <option value="">{INQUIRY_FORM.servicePlaceholder}</option>
            {INQUIRY_FORM.services.map((service) => (
              <option key={service} value={service}>
                {service}
              </option>
            ))}
          </select>
        </Field>

        <Field id={ids.message} name="message" label={fields.message.label} required error={errors.message}>
          <textarea
            id={ids.message}
            name="message"
            rows={5}
            required
            className="cf-input cf-textarea"
            placeholder={fields.message.placeholder}
            value={values.message}
            onChange={onChange}
            aria-invalid={errors.message ? 'true' : undefined}
            aria-describedby={describedBy('message')}
          />
        </Field>

        <div className="cf-actions">
          <button type="submit" className="pk-button cf-submit">
            {INQUIRY_FORM.submit}
            <ArrowIcon />
          </button>
          <p className="cf-disclaimer" role="status">
            {INQUIRY_FORM.disclaimer}
            {prepared ? <span className="sr-only"> Your email app should now be open.</span> : null}
          </p>
        </div>
      </form>
    </section>
  )
}
