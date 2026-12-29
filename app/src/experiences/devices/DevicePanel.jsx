// DEVICES · The calm part after the scenes of a component: a navy panel that rises over the
// last picture, with one card for each step, its points and its link.
import Arrow from '../../components/Arrow'
import { jumpTo } from '../phase00/jump'
import { stopFor } from './stops'
import styles from './devices.module.css'

function CardLink({ text, way }) {
  const stop = stopFor(way)
  return stop && (
    <button type="button" className={styles.link} onClick={() => jumpTo(stop.scene, stop.arrive)}>{text} <Arrow /></button>
  )
}

export default function DevicePanel({ label, cards }) {
  return (
    <section className={styles.panel} aria-label={label}>
      <ul className={styles.cards} data-columns={cards.length % 3 ? 2 : 3}>
        {cards.map(({ title, points, link }) => (
          <li key={title} className={styles.card}>
            <h3 className={styles.title}>{title}</h3>
            <ul className={styles.points}>
              {points.map((point) => <li key={point}>{point}</li>)}
            </ul>
            {link && <CardLink {...link} />}
          </li>
        ))}
      </ul>
    </section>
  )
}
