// P09-C02 · Contact Channels: phone, email, government and talent as real
// links. One at a time while its key plays, then all four together.
import { useContext, useState } from 'react'
import Cue from '../../ui/Cue'
import { StillContext } from '../../ui/still'
import text from '../../ui/text.module.css'
import { KeyLinks, RisingKeys } from './ChannelKeys'
import { body, channels, eyebrow, title } from './content'
import styles from './styles.module.css'

export const id = 'P09-C02'
export const name = title
export const picture = 36.5

export function Overlay() {
  const still = useContext(StillContext)
  const [lit, setLit] = useState(-1) // the channel that is pointed at, on its text or on its key
  return (
    <>
      <Cue from={25.5} to={27.2}>
        <p className={text.eyebrow}>{eyebrow}</p>
        <h2 className={text.title}>{title}</h2>
        <p className={text.body}>{body}</p>
      </Cue>
      {!still && channels.map(({ kind, title: channel, body: line, href, at }) => (
        <Cue key={kind} from={at + 0.35} to={at + 2.35}>
          <p className={text.eyebrow}>{kind}</p>
          <h3 className={text.title}><a className={text.link} href={href}>{channel}</a></h3>
          <p className={text.body}>{line}</p>
        </Cue>
      ))}
      {!still && <RisingKeys lit={lit} />}
      {!still && <KeyLinks onLight={setLit} />}
      <Cue from={35.3} to={37.4}>
        <ul className={styles.list} data-lit={lit >= 0}>
          {channels.map(({ kind, title: channel, body: line, href }, i) => (
            <li key={kind} data-lit={lit === i} onPointerEnter={() => setLit(i)} onPointerLeave={() => setLit(-1)} onFocus={() => setLit(i)} onBlur={() => setLit(-1)}>
              <p className={`${text.eyebrow} ${styles.kind}`}>{kind}</p>
              <a className={`${text.link} ${styles.channel}`} href={href}>{channel}</a>
              <p className={styles.line}>{line}</p>
            </li>
          ))}
        </ul>
      </Cue>
    </>
  )
}
