// P09-C05 · Global Presence: the title and the five office labels. Scene.jsx
// moves the labels to their towers.
import { useContext } from 'react'
import { offices } from '../../story/offices'
import Cue from '../../ui/Cue'
import { StillContext } from '../../ui/still'
import text from '../../ui/text.module.css'
import styles from './styles.module.css'

export const id = 'P09-C05'
export const name = 'Our Global Presence'

export function Overlay() {
  const still = useContext(StillContext)
  return (
    <>
      <Cue from={30.8} to={35}><h2 className={text.title}>Our Global Presence</h2></Cue>
      <ul className={still ? styles.list : undefined}>
        {offices.map(({ name: office, address, label, line }) => (
          <li key={office}>
            {!still && <span ref={line} className={styles.line} />}
            <div ref={label} className={still ? undefined : styles.label}>
              <strong className={styles.name}>{office}</strong>
              <address className={styles.address}>{address.map((part) => <span key={part}>{part}</span>)}</address>
            </div>
          </li>
        ))}
      </ul>
    </>
  )
}
