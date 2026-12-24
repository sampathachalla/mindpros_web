// P04-C01 · Products Introduction (LCG05). Running head, display headline,
// body and the link that goes straight to the P04-C02 carousel.
import { scrollToY } from '../../../../core/scrolling/LenisProvider'
import editorial from '../../editorial.module.css'
import { content } from './content'
import styles from './styles.module.css'

const showCopy = content.approved || import.meta.env.DEV

function goToCarousel() {
  const el = document.getElementById('P04-C02')
  if (el) scrollToY(el.getBoundingClientRect().top + window.scrollY)
}

export default function Overlay() {
  if (!showCopy) return null
  return (
    <div className={styles.copy}>
      <header className={editorial.runhead} data-fade>
        <span>04</span>
        <span>{content.eyebrow}</span>
        <span>{content.products.length} accelerators</span>
      </header>
      {!content.approved && <p className={`${editorial.draft} ${styles.draft}`}>Draft copy · not approved for visitors</p>}
      <h2 id="p04-c01-title" className={editorial.display} data-lines>
        <span className={editorial.line} data-line data-shift="-1"><span>{content.line1}</span></span>
        <span className={`${editorial.line} ${editorial.muted}`} data-line data-shift="1"><span>{content.line2}</span></span>
      </h2>
      <div className={styles.split}>
        <p className={editorial.lede} data-fade data-speed="0.06">{content.body}</p>
        <button type="button" className={editorial.link} data-fade onClick={goToCarousel}>
          {content.cta} <span aria-hidden="true">↓</span>
        </button>
      </div>
    </div>
  )
}
