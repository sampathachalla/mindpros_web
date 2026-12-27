// P09-C04 · Contact Form: a real form beside the message press. A filled field
// moves its mechanism in the picture. Submitting folds the letter and opens an
// email draft; nothing is sent or stored here, and the answers stay in the form.
import { useContext, useEffect, useRef } from 'react'
import { FORM_AT, onStory, play, ss } from '../../story/clock'
import { form, setDrafted, useDrafted } from '../../story/form'
import Cue from '../../ui/Cue'
import { StillContext } from '../../ui/still'
import text from '../../ui/text.module.css'
import { draftLink, eyebrow, fields, how, INQUIRY_EMAIL, intro, note, phone, review, submit, title } from './content'
import styles from './styles.module.css'
import Arrow from '../../../../components/Arrow'

export const id = 'P09-C04'
export const name = title
export const picture = FORM_AT

const FOLD = 1700 // ms from the click to the sealed envelope

function Field({ field: { id: fieldId, label, long, options, none, ...props } }) {
  const onChange = (e) => { form.filled[props.name] = e.target.value.trim() !== '' }
  const Input = options ? 'select' : long ? 'textarea' : 'input'
  return (
    <div className={long ? styles.wide : undefined}>
      <label htmlFor={fieldId}>{props.required && <span aria-hidden="true">* </span>}{label}</label>
      <Input id={fieldId} {...props} {...(long && { rows: 4, 'data-lenis-prevent': true })} onChange={onChange}>
        {options && [<option key="" value="">{none}</option>, ...options.map((option) => <option key={option}>{option}</option>)]}
      </Input>
    </div>
  )
}

export function Overlay() {
  const still = useContext(StillContext)
  const drafted = useDrafted()
  const sheet = useRef(null)
  const wait = useRef(0)

  useEffect(() => {
    if (still) return undefined
    return onStory((T) => {
      const opacity = ss(55.6, 56.4, T) * (1 - ss(57.1, 57.4, T))
      const { style } = sheet.current
      style.opacity = opacity
      style.visibility = opacity > 0.01 ? 'visible' : 'hidden'
      style.transform = `translateY(${(1 - ss(55.6, 56.6, T)) * 24}px)`
    })
  }, [still])
  useEffect(() => () => clearTimeout(wait.current), [])

  const onSubmit = (e) => {
    e.preventDefault()
    const link = draftLink(new FormData(e.currentTarget))
    setDrafted()
    if (still) {
      window.location.href = link
      return
    }
    play(FORM_AT, 58.95)
    clearTimeout(wait.current)
    wait.current = setTimeout(() => { window.location.href = link }, FOLD)
  }

  return (
    <>
      <div ref={sheet} className={still ? styles.flow : styles.sheet} data-floating={still ? undefined : true}>
        <div>
          <p className={text.eyebrow}>{eyebrow}</p>
          <h2 id="lcg09-form-title" className={text.title}>{title}</h2>
          <p className={text.body}>
            {intro[0]}<a className={text.link} href={phone.href}>{phone.text}</a>
            {intro[1]}<a className={text.link} href={`mailto:${INQUIRY_EMAIL}`}>{INQUIRY_EMAIL}</a>{intro[2]}
          </p>
        </div>
        <form className={styles.form} onSubmit={onSubmit} aria-labelledby="lcg09-form-title">
          <div className={styles.fields}>{fields.map((field) => <Field key={field.id} field={field} />)}</div>
          <p className={styles.small}>{how}</p>
          <button type="submit" className={`${text.action} ${styles.submit}`}>{submit} <Arrow /></button>
          <p className={styles.small}>{note}</p>
          {still && drafted && <p className={text.body} role="status">{review}</p>}
        </form>
      </div>
      {!still && drafted && (
        <Cue from={57.9} to={59.3} top>
          <p className={text.title} role="status">{review}</p>
          <p className={text.body}>{note}</p>
        </Cue>
      )}
    </>
  )
}
