// P03-C01 · Capabilities Introduction (LCG03). Website text for this component, from content.js.
import ContentBlocks from '../../../../components/cinematic/ContentBlocks'
import { content } from './content.js'

export default function Content() {
  return <ContentBlocks blocks={content.blocks} />
}
