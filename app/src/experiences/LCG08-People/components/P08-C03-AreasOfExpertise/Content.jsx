// P08-C03 · Areas Of Expertise (LCG08). Website text for this component, from content.js.
import ContentBlocks from '../../../../components/cinematic/ContentBlocks'
import { content } from './content.js'

export default function Content() {
  return <ContentBlocks blocks={content.blocks} />
}
