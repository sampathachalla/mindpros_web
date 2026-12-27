// P06-C01 · Clients Introduction: the tie of the MindPROS logo on the central processor of the router.
import { story } from '../../story/clock'
import { stillOf } from '../../story/film'
import styles from '../../ui/clients.module.css'
import Cue from '../../ui/Cue'
import { body, eyebrow, title } from './content'

export const id = 'P06-C01'
export const name = 'Clients introduction'

const Text = () => (
  <>
    <p className={styles.eyebrow}>{eyebrow}</p>
    <h2 className={styles.title}>{title}</h2>
    <p className={styles.body}>{body}</p>
  </>
)

// Comes in once the camera is inside the router.
export const Overlay = () => <Cue from={story.scenes[id][0] + 0.8} to={story.signal.Figures}><Text /></Cue>

export const Still = () => (
  <>
    <img className={styles.photo} src={stillOf('Intro')} width="1280" height="720" alt="" loading="lazy" />
    <Text />
  </>
)
