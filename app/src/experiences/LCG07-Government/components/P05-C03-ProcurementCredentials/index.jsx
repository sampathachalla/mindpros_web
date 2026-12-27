// P05-C03 · Procurement credentials (LCG07). Text: the section title and one
// block under each platform, one at a time on phones. 3D: Scene.jsx.
import { story } from '../../story/clock'
import { SHOW_UNCONFIRMED } from '../../group.config'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import Cue from '../../ui/Cue'
import text from '../../ui/text.module.css'
import { credentials, intro } from './content'
import Icon from './Icon'
import { labels } from './labels'
import styles from './styles.module.css'

export const id = 'P05-C03'
export const name = 'Procurement credentials'

export function Overlay() {
  const { mobile } = useDeviceProfile()
  return (
    <>
      <Cue from={intro.from} to={intro.to} place="top">
        <p className={text.eyebrow}>{intro.eyebrow}</p>
        <h2 className={text.headline}>{intro.headline[0]}<em>{intro.headline[1]}</em></h2>
        <p className={text.body}>{intro.body}</p>
      </Cue>
      {credentials.map(({ object, title, value, note, tag, confirmed, checked }, i) => (confirmed || SHOW_UNCONFIRMED) && (
        <Cue key={title} ref={labels[i]} place="label" from={story.ht[i]} to={mobile && i < 3 ? story.ht[i + 1] : intro.to}>
          <Icon name={object} className={styles.icon} />
          <h3 className={styles.title}>{title}</h3>
          <strong className={styles.value}>{value}</strong>
          <p className={styles.note}>{note}</p>
          {(checked || SHOW_UNCONFIRMED) && <span className={`${styles.tag} ${tag === 'Verified' ? styles.verified : ''}`}>{tag}</span>}
        </Cue>
      ))}
    </>
  )
}
