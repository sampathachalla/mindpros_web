// P06-C03 · Delivery Context: three stations on the board behind the clients. A
// switch with three routes, a shield with three rings, an array of nine modules.
import { story } from '../../story/clock'
import { stillOf } from '../../story/film'
import styles from '../../ui/clients.module.css'
import Cue from '../../ui/Cue'
import { ENVIRONMENTS, heading } from './content'

export const id = 'P06-C03'
export const name = 'Delivery context'

const { signal, stops } = story
const changes = [signal.Delivery + 0.5, stops.Public + 1, stops.Regulated + 1, stops.Scaled + 0.9]

export const Overlay = () => ENVIRONMENTS.map(({ stop, title, body }, i) => (
  <Cue key={stop} from={changes[i]} to={changes[i + 1]}>
    <p className={styles.eyebrow}>{heading}</p>
    <h2 className={styles.title}>{title}</h2>
    <p className={styles.body}>{body}</p>
  </Cue>
))

export const Still = () => (
  <>
    <img className={styles.photo} src={stillOf('Regulated')} width="1280" height="720" alt="" loading="lazy" />
    <h2 className={styles.title}>{heading}</h2>
    {ENVIRONMENTS.map(({ stop, title, body }) => (
      <div key={stop}>
        <h3 className={styles.eyebrow}>{title}</h3>
        <p className={styles.body}>{body}</p>
      </div>
    ))}
  </>
)
