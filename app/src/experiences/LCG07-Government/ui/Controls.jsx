// LCG07 · the contract link. Wide screens have it in the header (phase00/SectionNav.jsx).
import { CONTRACT_URL } from '../group.config'
import styles from './controls.module.css'

export const CONTRACT_LABEL = 'View contract DIR-CPO-5652'

export default function Controls() {
  return <a className={styles.contract} href={CONTRACT_URL} target="_blank" rel="noopener noreferrer">{CONTRACT_LABEL}</a>
}
