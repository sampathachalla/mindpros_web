// P09-C05 · Global Presence (LCG09). Text overlays and visual elements over the media.
import OverlayLayer from '../../../../components/cinematic/OverlayLayer'
import { content } from './content.js'

export default function Overlay() {
  return <OverlayLayer items={content.overlays} />
}
