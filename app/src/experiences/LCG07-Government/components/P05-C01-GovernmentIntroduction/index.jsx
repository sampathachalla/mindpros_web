// P05-C01 · Government introduction (LCG07). The gold light crosses the district
// to the empty plot, then leads through the civic hall and under the monitor's
// ribbon cable, between its real circuit boards, towards Texas. 3D: Scene.jsx.
import { goTo } from '../../story/clock'
import Cue from '../../ui/Cue'
import text from '../../ui/text.module.css'
import { content } from './content'
import Arrow from '../../../../components/Arrow'

export const id = 'P05-C01'
export const name = 'Government introduction'

export function Overlay() {
  const { from, to, eyebrow, headline, body, action } = content
  return (
    <Cue from={from} to={to}>
      <p className={text.eyebrow}>{eyebrow}</p>
      <h2 className={text.headline}>{headline[0]}<em>{headline[1]}</em></h2>
      <p className={text.body}>{body}</p>
      <button type="button" className={text.action} onClick={() => goTo(action.to)}>{action.label} <Arrow to="down" /></button>
    </Cue>
  )
}
