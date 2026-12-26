// P08-C01 · Careers Introduction: the drawing is ready, only its owner is missing.
// The first line comes with the drawing, the second with the blank badge.
import Cue from '../../ui/Cue'
import Later from '../../ui/Later'
import text from '../../ui/text.module.css'
import { body, eyebrow, title } from './content'

export const id = 'P08-C01'
export const name = 'Careers at MindPROS'
export const picture = 9.7

export function Overlay() {
  return (
    <Cue from={4.9} to={10.6}>
      <p className={text.eyebrow}>{eyebrow}</p>
      <h2 className={text.title}>
        <span className={text.line}>{title[0]} </span>
        <Later at={8} className={text.line}>{title[1]}</Later>
      </h2>
      <Later at={8.6} as="p" className={text.body}>{body}</Later>
    </Cue>
  )
}
