// P02-C03 · Company Statistics: fourteen rings, then the receiver fields, then all
// three together. The figures are live text; only the count of the rings is in the film.
import { story } from '../../story/clock'
import { stillOf } from '../../story/film'
import styles from '../../ui/clients.module.css'
import Cue from '../../ui/Cue'
import { FIGURES, name } from './content'

export const id = 'P02-C03'
export { name }

const { signal, stops } = story
const times = [signal.Figures, ...FIGURES.slice(1).map(({ stop }) => stops[stop] - 0.9), stops.Figures - 0.9]

export const Overlay = () => FIGURES.map(({ stop, figure, caption }, i) => (
  <Cue key={stop} from={times[i] + 0.1} to={times[i + 1]}>
    <h2 className={styles.title}><span className={styles.figure}>{figure}</span> {caption}</h2>
  </Cue>
))

export const Still = () => (
  <>
    <img className={styles.photo} src={stillOf('Figures')} width="1280" height="720" alt="" loading="lazy" />
    {FIGURES.map(({ stop, figure, caption }) => <p key={stop} className={styles.title}>{`${figure} ${caption}`}</p>)}
  </>
)
