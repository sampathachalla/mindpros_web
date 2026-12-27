// LCG06 · the clients of one sector as a plain grid: the logo on a pale card.
import { clientsOf, logoUrl } from '../story/film'
import styles from './clients.module.css'

export default function ClientList({ sector }) {
  return (
    <ul className={styles.list}>
      {clientsOf(sector).map(({ id, name, file, w, h }) => (
        <li key={id}>
          <span className={styles.card}><img src={logoUrl(file)} width={w} height={h} alt={name} loading="lazy" /></span>
        </li>
      ))}
    </ul>
  )
}
