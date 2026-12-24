// TR_LCG06_to_LCG07 · Into the vertical monitor, through its pixels, to the
// city. The pictures come from the shared desk, pixel field and city.
import Cue from '../../ui/Cue'
import text from '../../ui/text.module.css'

export const id = 'TR_LCG06_to_LCG07'
export const name = 'Government technology services'

export function Overlay() {
  return (
    <Cue from={0.5} to={3.3}>
      <h2 className={text.title}>Government <em>Technology Services</em></h2>
    </Cue>
  )
}
