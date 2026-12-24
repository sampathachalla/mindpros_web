// P09-C04 · Contact Form: a real form over the opened Enter key. Submitting
// presses Enter in the world and opens an email draft; nothing is sent or stored
// here. Two endings: draft prepared, or scrolled past.
import { useContext, useEffect, useRef } from 'react'
import { ease, goTo, mix, onStory, play, RESUME, ss } from '../../story/clock'
import { form, openForm, setDrafted, useDrafted } from '../../story/form'
import Cue from '../../ui/Cue'
import { StillContext } from '../../ui/still'
import text from '../../ui/text.module.css'
import { draft } from '../P09-C03-InquiryGuidance/content'
import { draftLink, endings, fields, submit, title } from './content'
import styles from './styles.module.css'

export const id = 'P09-C04'
export const name = title

const PRESS = 1000 // ms from the click to Enter going down in the world

function Field({ field: { id: fieldId, label, long, options, ...props } }) {
  const onChange = (e) => {
    form.filled[props.name] = e.target.value.trim() !== ''
    if (!long) return
    form.typed += 1
    form.typedAt = performance.now() / 1000
  }
  const Input = options ? 'select' : long ? 'textarea' : 'input'
  return (
    <div className={long ? styles.wide : undefined}>
      <label htmlFor={fieldId}>{label}</label>
      <Input id={fieldId} {...props} {...(long && { rows: 4, 'data-lenis-prevent': true })} onChange={onChange}>
        {options && ['', ...options].map((option) => <option key={option}>{option}</option>)}
      </Input>
    </div>
  )
}

function Form() {
  const still = useContext(StillContext)
  const sheet = useRef(null)
  const wait = useRef(0)

  useEffect(() => {
    if (still) return undefined
    return onStory((T) => {
      // It rises out of Enter, opens to face the visitor, and folds back down into it.
      const rise = ss(98.9, 100.2, T)
      const open = ss(100, 101.8, T)
      const close = ss(113, 113.8, T)
      const opacity = ss(98.8, 99.2, T) * (1 - ss(113.5, 113.8, T))
      const el = sheet.current
      el.style.opacity = opacity
      el.style.visibility = opacity > 0.01 ? 'visible' : 'hidden'
      el.style.transform = `translate(-50%, -50%) translateY(${mix(mix(34, 18, rise), 0, open) + 30 * close}vh) perspective(1400px) rotateX(${mix(78, 0, ease(open))}deg) scale(${mix(0.45, 1, open) * (1 - 0.85 * close)})`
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
    goTo(RESUME)
    play(RESUME, 116)
    clearTimeout(wait.current)
    wait.current = setTimeout(() => { window.location.href = link }, PRESS)
  }

  return (
    <form ref={sheet} className={still ? styles.flow : styles.form} data-floating={still ? undefined : true} onSubmit={onSubmit} aria-labelledby="lcg09-form-title">
      <h2 id="lcg09-form-title" className={styles.title}>{title}</h2>
      <div className={styles.fields}>{fields.map((field) => <Field key={field.id} field={field} />)}</div>
      <button type="submit" className={text.action}>{submit}</button>
    </form>
  )
}

function Ending() {
  const drafted = useDrafted()
  const still = useContext(StillContext)
  const line = import.meta.env.DEV && (drafted ? endings.drafted : endings.passed)
  if (still && !drafted) return null
  if (drafted) return line && <Cue from={still ? 0 : 124.2}><p className={text.title} role="status">{line}</p></Cue>
  return (
    <Cue from={124.2}>
      {line && <p className={text.title}>{line}</p>}
      <button type="button" className={text.action} onClick={openForm}>{draft.action}</button>
    </Cue>
  )
}

export function Overlay() {
  const still = useContext(StillContext)
  return (
    <>
      {!still && <Cue from={95.2} to={98.8}><p className={text.title}>{title}</p></Cue>}
      <Form />
      <Ending />
    </>
  )
}
