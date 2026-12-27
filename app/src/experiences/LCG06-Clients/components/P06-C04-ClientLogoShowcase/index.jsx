// P06-C04 · Client Logo Showcase: every client connected in one picture. The
// logos themselves stand on the film (ui/Tiles). The text leaves before the camera does.
import { story } from '../../story/clock'
import { stillOf } from '../../story/film'
import styles from '../../ui/clients.module.css'
import Cue from '../../ui/Cue'
import { title } from './content'

export const id = 'P06-C04'
export const name = 'All clients'

export const Overlay = ({ onAll }) => (
  <Cue from={story.stops.All - 0.9} to={story.dur - 1.4} side="bottom">
    <h2 className={styles.title}>{title}</h2>
    <button type="button" className={styles.button} onClick={onAll}>View All Clients</button>
  </Cue>
)

export const Still = () => <img className={styles.photo} src={stillOf('All')} width="1280" height="720" alt="" loading="lazy" />
