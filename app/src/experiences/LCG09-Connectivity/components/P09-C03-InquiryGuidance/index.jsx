// P09-C03 · Inquiry Guidance: four questions and the way to the form.
import { openForm } from '../../story/form'
import Cue from '../../ui/Cue'
import text from '../../ui/text.module.css'
import { draft, questions, title } from './content'

export const id = 'P09-C03'
export const name = title

export function Overlay() {
  return (
    <>
      <Cue from={72.1} to={74.2}><h2 className={text.title}>{title}</h2></Cue>
      {questions.map((question) => (
        <Cue key={question.title} from={question.from} to={question.to}>
          <h3 className={text.title}>{question.title}</h3>
          <p className={text.body}>{question.body}</p>
        </Cue>
      ))}
      <Cue from={90.95} to={93.2}>
        <h3 className={text.title}>{draft.title}</h3>
        <p className={text.body}>{draft.body}</p>
        <button type="button" className={text.action} onClick={openForm}>{draft.action}</button>
      </Cue>
    </>
  )
}
