// P09-C01 · Contact Introduction: the text stands in the middle above the keyboard,
// and comes in like every other text (text_style.md, section 5). On phones it stands
// below the keyboard.
import { useContext } from 'react'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import Cue from '../../ui/Cue'
import OnPicture from '../../ui/OnPicture'
import { StillContext } from '../../ui/still'
import text from '../../ui/text.module.css'
import { body, eyebrow, title } from './content'

export const id = 'P09-C01'
export const name = 'Start with the need'
export const picture = 10.9

export function Overlay() {
  const still = useContext(StillContext)
  const { mobile } = useDeviceProfile()
  const above = !still && !mobile
  const words = (
    <Cue from={3.1} to={11.45} center={above}>
      <p className={text.eyebrow}>{eyebrow}</p>
      <h2 className={text.title}>{title[0]} <span className={text.blue}>{title[1]}</span></h2>
      <p className={text.body}>{body}</p>
    </Cue>
  )
  return above ? <OnPicture>{words}</OnPicture> : words
}
