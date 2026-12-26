// LCG06 · the clients of one sector as a plain grid: logo on a pale card, name below.
import { clientsOf, logoUrl } from '../story/film'
import styles from './clients.module.css'

export default function ClientList({ sector }) {
  return (
    <ul className={styles.list}>
      {clientsOf(sector).map(({ id, name, file, w, h }) => (
        <li key={id}>
          <span className={styles.card}><img src={logoUrl(file)} width={w} height={h} alt="" loading="lazy" /></span>
          {name}
        </li>
      ))}
    </ul>
  )
}
