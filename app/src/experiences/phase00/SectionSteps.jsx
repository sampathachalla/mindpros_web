// PHASE00 · The section before this one (bottom left) and the one after it (bottom
// right), by name, in the order of the desk navigation (deskLinks.js).
import { jumpTo } from './jump'
import styles from './pcNav.module.css'
import Arrow from '../../components/Arrow'

// Where each section is entered: the scene of its first topic, and the share of its
// scroll at which that topic can be read (the same as in SectionNav.jsx).
const ENTRANCES = [
  ['About Us', 'PC-OVERVIEW'],
  ['Capabilities', 'P03-C01', 0.13],
  ['AI & Technology', 'P07-C01', 0.13],
  ['Products', 'P04-C01', null],
  ['Clients', 'P06-C01', 0.845],
  ['Government', 'P05-C01', 0.415],
  ['Careers', 'P08-C01', 0.8],
  ['Contact Us', 'P09-C01', 0.86],
]

// from: how many topics come in before the buttons.
export default function SectionSteps({ name, from }) {
  const here = ENTRANCES.findIndex(([label]) => label === name)
  const steps = [['Previous', ENTRANCES[here - 1]], ['Next', ENTRANCES[here + 1]]].filter(([, entrance]) => entrance)
  return (
    <div className={styles.steps} role="group" aria-label="Other sections">
      {steps.map(([way, [label, scene, share]], i) => (
        <div key={way} className={styles.item} data-way={way} style={{ '--i': from + i }}>
          <button type="button" className={styles.step} aria-label={`${way} section: ${label}`} onClick={() => jumpTo(scene, share)}>
            {way === 'Previous' && <Arrow to="left" />}
            {label}
            {way === 'Next' && <Arrow />}
          </button>
        </div>
      ))}
    </div>
  )
}
