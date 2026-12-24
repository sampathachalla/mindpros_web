// P04-C05 · AI Product Capabilities (LCG05). Running head, headline, lead and
// the link, which raises the P11 branch hook (transitions.js).
import editorial from '../../editorial.module.css'
import { content } from './content'
import styles from './styles.module.css'
import { exploreAIUseCase } from './transitions'

// The headline (word for word from content.js) set on two lines.
const words = content.headline.split(' ')
const half = Math.ceil(words.length / 2)
const LINES = [words.slice(0, half).join(' '), words.slice(half).join(' ')]

export default function Overlay() {
  return (
    <div className={styles.copy}>
      <div className={editorial.runhead} data-fade>
        <span>04.3</span>
        <span>{content.eyebrow}</span>
        <span />
      </div>
      {!content.approved && <p className={`${editorial.draft} ${styles.draft}`}>Draft copy · not approved for visitors</p>}
      <h2 className={editorial.displaySmall} data-lines>
        <span className={editorial.line} data-line><span>{LINES[0]}</span></span>
        <span className={`${editorial.line} ${editorial.muted}`} data-line><span>{LINES[1]}</span></span>
      </h2>
      <p className={`${editorial.lede} ${styles.lede}`} data-fade>{content.lead}</p>
      <button type="button" className={editorial.link} data-fade onClick={exploreAIUseCase}>
        {content.cta} <span aria-hidden="true">→</span>
      </button>
    </div>
  )
}
