// P06-C04 · Client Logo Showcase: every client connected in one picture. The
// logos themselves stand on the film (ui/Tiles).
import { story } from '../../story/clock'
import styles from '../../ui/clients.module.css'
import Cue from '../../ui/Cue'
import { body, title } from './content'

export const id = 'P06-C04'
export const name = 'All clients'

export const Overlay = ({ onAll }) => (
  <Cue from={story.stops.All - 0.9} to={story.dur} side="top">
    <h2 className={styles.title}>{title}</h2>
    <p className={styles.body}>{body}</p>
    <button type="button" className={styles.button} onClick={onAll}>View All Clients</button>
  </Cue>
)

export const Still = () => <p className={styles.body}>{body}</p>
