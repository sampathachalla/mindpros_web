// TR_LCG07_to_LCG08 · The city turns gold and becomes the picture on the vertical
// monitor again; the camera pulls back and goes to the webcam. The gold wave is
// in City.jsx, the camera in director.js, the webcam's light in Desk.jsx.
import Cue from '../../ui/Cue'
import text from '../../ui/text.module.css'

export const id = 'TR_LCG07_to_LCG08'
export const name = 'Mission delivery'

export function Overlay() {
  return (
    <Cue from={82.4} to={84.8}>
      <h2 className={text.headline}>Mission delivery with a <em>procurement path.</em></h2>
    </Cue>
  )
}
