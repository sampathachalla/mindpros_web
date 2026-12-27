// PHASE00 · The text of the PC overview, also shown at the end of the zoom (PcArrival.jsx).
import styles from './pcScenes.module.css'

export default function PcOverviewText({ open = null, onToggle, children }) {
  return (
    <div className={styles.copy} data-open={open !== null}>
      <p className={styles.eyebrow} data-eyebrow>INSIDE MINDPROS</p>
      <h2 className={styles.headline}>
        {['Who we are and', 'how we deliver.'].map((line) => (
          <span key={line} className={styles.mask}><span data-line>{line}</span></span>
        ))}
      </h2>
      <p className={styles.lead} data-late>Learn who we are, what we believe, and how we take technology work from the first need to daily operation. Scroll to follow the story, or select a topic.</p>
      <button type="button" className={styles.toggle} data-late aria-expanded={open === 'all'} aria-controls="pc-chapters" onClick={onToggle}>
        See all 8 topics <span aria-hidden="true">{open === 'all' ? '−' : '+'}</span>
      </button>
      {children}
    </div>
  )
}
