// P04-C03 · Solution Categories (LCG05). The three categories as full-width
// rows: number, title and text on one side, the category's rendered film on the
// other (alternating), drifting at a different depth from the text.
import editorial from '../../editorial.module.css'
import SectionFilm from '../../SectionFilm'
import { content } from './content'
import styles from './styles.module.css'

const FILMS = ['sol01', 'sol02', 'sol03']

export default function Interactions() {
  return (
    <div className={styles.rows} data-rows>
      {content.categories.map((category, i) => (
        <article key={category.id} className={styles.row} aria-labelledby={`p04-c03-${category.id}`}>
          <div className={styles.text} data-fade data-story-text>
            <span className={editorial.number}>{String(i + 1).padStart(2, '0')}</span>
            <h3 id={`p04-c03-${category.id}`} className={styles.title}>{category.title}</h3>
            <p className={styles.body}>{category.text}</p>
          </div>
          <figure className={styles.figure} data-speed={i % 2 ? '-0.12' : '0.12'}>
            <SectionFilm name={FILMS[i]} />
          </figure>
        </article>
      ))}
    </div>
  )
}
