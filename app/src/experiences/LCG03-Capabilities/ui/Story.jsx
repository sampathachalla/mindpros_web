// LCG03 + LCG04 · the text of one component: its heading, then one card per
// shot. The words are in the content.js of the component; *stars* mark the
// highlighted part of a title.
import { goShot, visit } from './travel'
import { story } from '../story/clock'
import { stillOf } from '../story/film'
import Capabilities from './Capabilities'
import Cue from './Cue'
import text from './text.module.css'
import Arrow from '../../../components/Arrow'

const Rich = ({ children }) => children.split('*').map((part, i) => (i % 2 ? <em key={part}>{part}</em> : part))
const HEADING = 3.3 // seconds the heading of a component takes in its first shot

export default function Story({ content: { heading, cards = [] } }) {
  return (
    <>
      <Cue id={`text-${heading.shot}-heading`} from={story.shots[heading.shot].from + heading.from} to={story.shots[heading.shot].from + heading.to} picture={cards.length ? null : stillOf(heading.shot)}>
        <p className={text.label}>{heading.label}</p>
        <h2 className={text.title}><Rich>{heading.title}</Rich></h2>
        <p className={text.body}>{heading.body}</p>
        {heading.capabilities && <Capabilities withText />}
        {heading.link && <button type="button" className={text.action} onClick={() => goShot(heading.link.shot)}>{heading.link.text} <Arrow to="down" /></button>}
      </Cue>
      {cards.map(({ shot, label, title, body, points, link }, i) => (
        <Cue key={shot} id={`text-${shot}`} from={story.shots[shot].from + (i === 0 ? HEADING : (story.shots[shot].enter ?? 0) + 0.55)} to={story.shots[shot].to - (story.shots[shot].exit ? 1 : 0.3)} picture={stillOf(shot)}>
          <p className={text.label}>{label}</p>
          <h3 className={text.name}>{title}</h3>
          <p className={text.body}>{body}</p>
          {points && <ul className={text.points}>{points.map((point) => <li key={point}>{point}</li>)}</ul>}
          {link && <button type="button" className={text.action} onClick={() => visit(link.way)}>{link.text} <Arrow /></button>}
        </Cue>
      ))}
    </>
  )
}
