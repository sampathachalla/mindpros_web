// LCG08 → LCG09 · the dark keyboard. A key presses itself and the Signal wakes.
import Cue from '../../ui/Cue'
import text from '../../ui/text.module.css'

export const id = 'TR_LCG08_to_LCG09'
export const name = 'The dark keyboard'

export function Overlay() {
  // New line, waits for the owner's approval: development server only.
  if (!import.meta.env.DEV) return null
  return <Cue from={6.9} to={9.7}><p className={text.title}>Every connection starts with a key.</p></Cue>
}
