// P05-C02 · Featured contract (LCG07). Machined blocks rise and build Texas, a
// gold line draws its border, and the contract sheet opens into the panel. 3D: Scene.jsx.
import { CONTRACT_URL, SHOW_UNCONFIRMED } from '../../group.config'
import Cue from '../../ui/Cue'
import text from '../../ui/text.module.css'
import { intro, panel } from './content'
import styles from './styles.module.css'

export const id = 'P05-C02'
export const name = 'Featured contract'

// The panel turns and grows out of the sheet. NARROW: as in ui/text.module.css.
const NARROW = window.matchMedia('(max-width: 767px), (orientation: portrait) and (max-width: 1024px)')
function open(el, k) {
  el.style.transform = NARROW.matches
    ? `translateY(${(1 - k) * 24}px)`
    : `translateY(-50%) perspective(1600px) rotateY(${(1 - k) * -38}deg) scale(${0.45 + 0.55 * k})`
}

export function Overlay() {
  return (
    <>
      <Cue from={intro.from} to={intro.to}>
        <p className={text.eyebrow}>{intro.eyebrow}</p>
        <h2 className={text.headline}>{intro.headline[0]}<em>{intro.headline[1]}</em></h2>
        <p className={text.body}>{intro.body}</p>
      </Cue>
      <Cue from={panel.from} to={panel.to} place="panel" enter={open}>
        <div className={styles.panel}>
          <div className={styles.side}>
            <p className={text.eyebrow}>{panel.agency}</p>
            <p className={styles.number}>{panel.number}</p>
            <p className={styles.subject}>{panel.subject}</p>
            {(panel.status.confirmed || SHOW_UNCONFIRMED) && <p className={styles.status}>{panel.status.text}</p>}
          </div>
          <div className={styles.main}>
            <h3>{panel.headline}</h3>
            {panel.body.map((p) => <p key={p}>{p}</p>)}
            <a className={styles.link} href={CONTRACT_URL} target="_blank" rel="noopener noreferrer">{panel.action}</a>
          </div>
        </div>
      </Cue>
    </>
  )
}
