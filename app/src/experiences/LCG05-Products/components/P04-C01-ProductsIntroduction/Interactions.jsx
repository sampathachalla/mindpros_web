// P04-C01 · Products Introduction (LCG05). The index of the five accelerators:
// code, name and tagline on a hairline that fills with the product's colour on
// hover or focus. Each entry opens its product in P04-C02. The columns drift
// at slightly different depths as the page scrolls.
import { selectProduct } from '../../selectProduct'
import { content } from './content'
import styles from './styles.module.css'

export default function Interactions() {
  return (
    <nav className={styles.index} aria-label="The five accelerators">
      {content.products.map((p, i) => (
        <button
          key={p.id}
          type="button"
          className={styles.entry}
          data-speed={(0.04 + i * 0.035).toFixed(3)}
          data-fade
          style={{ '--mini': p.art.color.main }}
          aria-label={`Open ${p.name}`}
          onClick={() => selectProduct('P04-C02', i)}
        >
          <span className={styles.code}>{p.code}</span>
          <span className={styles.name}>{p.name}</span>
          <span className={styles.tagline}>{p.tagline}</span>
        </button>
      ))}
    </nav>
  )
}
