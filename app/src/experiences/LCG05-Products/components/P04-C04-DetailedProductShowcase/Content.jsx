// P04-C04 · Detailed Product Showcase (LCG05). Website text for this component, from content.js.
import ContentBlocks from '../../../../components/cinematic/ContentBlocks'
import { content } from './content.js'

export default function Content() {
  return <ContentBlocks blocks={content.blocks} />
}
