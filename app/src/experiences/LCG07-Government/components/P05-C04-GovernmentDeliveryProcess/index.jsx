// P05-C04 · Government delivery process (LCG07). The city stands on the operations
// table and the empty plot is filled: gold plan, team, buildings, light. 3D: Scene.jsx.
import Cue from '../../ui/Cue'
import text from '../../ui/text.module.css'
import { intro, steps } from './content'

export const id = 'P05-C04'
export const name = 'Government delivery process'

export function Overlay() {
  return (
    <>
      <Cue from={intro.from} to={intro.to}>
        <p className={text.eyebrow}>{intro.eyebrow}</p>
        <h2 className={text.headline}>{intro.headline[0]}<em>{intro.headline[1]}</em></h2>
        <p className={text.body}>{intro.body}</p>
      </Cue>
      {steps.map((step, i) => (
        <Cue key={step.name} from={step.from} to={step.to}>
          <div className={text.step}>
            <span className={text.number}>{`0${i + 1}`}</span>
            <div>
              <p className={text.eyebrow}>{step.name}</p>
              <h3 className={text.headline}>{step.headline}</h3>
              <p className={text.body}>{step.body}</p>
            </div>
          </div>
        </Cue>
      ))}
    </>
  )
}
