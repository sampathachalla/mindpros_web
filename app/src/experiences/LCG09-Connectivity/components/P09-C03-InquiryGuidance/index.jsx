// P09-C03 · Inquiry Guidance: the four details of a useful message. Each line
// lights up when its mechanism stamps its plate; then the way to the form.
import { useContext, useEffect, useRef } from 'react'
import { mix, onStory, ss } from '../../story/clock'
import { openForm } from '../../story/form'
import Cue from '../../ui/Cue'
import { StillContext } from '../../ui/still'
import text from '../../ui/text.module.css'
import { body, details, draft, eyebrow, title } from './content'
import styles from './styles.module.css'
import Arrow from '../../../../components/Arrow'

export const id = 'P09-C03'
export const name = title
export const picture = 50.7

export function Overlay() {
  const still = useContext(StillContext)
  const items = useRef([])

  useEffect(() => {
    if (still) return undefined
    return onStory((T) => details.forEach(({ at }, i) => { items.current[i].style.opacity = mix(0.45, 1, ss(at, at + 0.25, T)) }))
  }, [still])

  return (
    <>
      <Cue from={40.7} to={50.1}>
        <p className={text.eyebrow}>{eyebrow}</p>
        <h2 className={text.title}>{title}</h2>
        <p className={text.body}>{body}</p>
        <ol className={styles.list}>
          {details.map(({ text: detail }, i) => <li key={detail} ref={(el) => { items.current[i] = el }} data-own-motion=""><span className={styles.number}>0{i + 1}</span>{detail}</li>)}
        </ol>
      </Cue>
      <Cue from={50.1} to={52.1}>
        <p className={text.eyebrow}>{draft.eyebrow}</p>
        <h3 className={text.title}>{draft.title}</h3>
        <p className={text.body}>{draft.body}</p>
        <button type="button" className={text.action} onClick={openForm}>{draft.action} <Arrow /></button>
      </Cue>
    </>
  )
}
