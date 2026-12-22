// P10-C01 · Staffing Introduction (LCG03). Text overlays and visual elements over the media.
import OverlayLayer from '../../../../components/cinematic/OverlayLayer'
import { content } from './content.js'

export default function Overlay() {
  return <OverlayLayer items={content.overlays} />
}
