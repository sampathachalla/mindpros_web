// PHASE00 · The section before this one (bottom left) and the one after it (bottom
// right), by name, in the order of the desk navigation (deskLinks.js).
import { enterSection } from './jump'
import styles from './pcNav.module.css'
import Arrow from '../../components/Arrow'

// The opening of each section, played from its start up to its first text, as after a click
// on its object on the desk (INSIDE in DeskZoom.jsx). start and end: [scene, share of its
// scroll]. A share just above 0: some sections show only once they have begun.
// The products are an ordinary page: no end.
const ENTRANCES = [
  ['About Us', { start: ['PHASE00', 0.03], end: ['PC-OVERVIEW', 0.42], seconds: 5 }],
  ['Capabilities', { start: ['P03-C01', 0.002], end: ['P03-C01', 0.8], seconds: 8 }],
  ['AI & Technology', { start: ['P07-C01', 0.002], end: ['P07-C01', 0.8], seconds: 8 }],
  ['Products', { start: ['P04-C01', null] }],
  ['Clients', { start: ['LCG06-ENTER', 0.002], end: ['LCG06-ENTER', 3.22], seconds: 11.6 }],
  ['Government', { start: ['TR_LCG06_to_LCG07', 0.002], end: ['TR_LCG06_to_LCG07', 1.4], seconds: 10.6 }],
  ['Careers', { start: ['LCG08-ENTER', 0.002], end: ['LCG08-ENTER', 2.3], seconds: 7 }],
  ['Contact Us', { start: ['TR_LCG08_to_LCG09', 0.002], end: ['TR_LCG08_to_LCG09', 1.845], seconds: 5.5 }],
]

// from: how many topics come in before the buttons.
export default function SectionSteps({ name, from }) {
  const here = ENTRANCES.findIndex(([label]) => label === name)
  const steps = [['Previous', ENTRANCES[here - 1]], ['Next', ENTRANCES[here + 1]]].filter(([, entrance]) => entrance)
  return (
    <div className={styles.steps} data-solid={name === 'Products'} role="group" aria-label="Other sections">
      {steps.map(([way, [label, opening]], i) => (
        <div key={way} className={styles.item} data-way={way} style={{ '--i': from + i }}>
          <button type="button" className={styles.step} aria-label={`${way} section: ${label}`} onClick={() => enterSection(opening)}>
            {way === 'Previous' && <Arrow to="left" />}
            {label}
            {way === 'Next' && <Arrow />}
          </button>
        </div>
      ))}
    </div>
  )
}
