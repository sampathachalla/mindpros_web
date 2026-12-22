// P06-C05 · Client Delivery Capabilities (LCG02). Text overlays and visual elements over the media.
import OverlayLayer from '../../../../components/cinematic/OverlayLayer'
import { content } from './content.js'

export default function Overlay() {
  return <OverlayLayer items={content.overlays} />
}
