// P04-C03 · Solution Categories (LCG05). Running head, headline and lead.
import editorial from '../../editorial.module.css'
import { content } from './content'
import styles from './styles.module.css'

export default function Overlay() {
  return (
    <header data-story-text className={styles.header}>
      <div className={editorial.runhead} data-fade>
        <span>04.1</span>
        <span>{content.eyebrow}</span>
        <span>{content.categories.length} categories</span>
      </div>
      <div className={styles.intro}>
        <h2 id="p04-c03-title" className={editorial.displaySmall} data-lines>
          <span className={editorial.line} data-line><span>{content.headline}</span></span>
        </h2>
        <div data-fade>
          <p className={editorial.lede}>{content.lead}</p>
          {!content.approved && <p className={styles.flag}>{content.leadFlag}</p>}
        </div>
      </div>
    </header>
  )
}
