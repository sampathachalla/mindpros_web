// P02-C03 · Company Statistics: the light over the logo forms one figure after
// the other, then all three. The film shows the figures; the captions are text.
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
    <h2 className={styles.title}><span className={styles.reader}>{`${figure} `}</span>{caption}</h2>
  </Cue>
))

export const Still = () => (
  <>
    <img className={styles.photo} src={stillOf('Figures')} width="1280" height="720" alt="" loading="lazy" />
    {FIGURES.map(({ stop, figure, caption }) => <p key={stop} className={styles.title}>{`${figure} ${caption}`}</p>)}
  </>
)
