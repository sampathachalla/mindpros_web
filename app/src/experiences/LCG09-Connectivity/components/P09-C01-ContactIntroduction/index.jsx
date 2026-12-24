// P09-C01 · Contact Introduction: the text over the scene.
import Cue from '../../ui/Cue'
import text from '../../ui/text.module.css'
import { lines, title } from './content'

export const id = 'P09-C01'
export const name = 'Start with the need'

export function Overlay() {
  return (
    <>
      <Cue from={title.from} to={title.to}><h2 className={text.title}>{title.text}</h2></Cue>
      {lines.map((line) => <Cue key={line.text} from={line.from} to={line.to}><p className={text.title}>{line.text}</p></Cue>)}
    </>
  )
}
