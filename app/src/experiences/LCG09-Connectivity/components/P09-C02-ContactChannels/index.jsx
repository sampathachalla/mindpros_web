// P09-C02 · Contact Channels: phone, mail, government and talent as real links.
import { useContext } from 'react'
import Cue from '../../ui/Cue'
import { StillContext } from '../../ui/still'
import text from '../../ui/text.module.css'
import { channels, title } from './content'

export const id = 'P09-C02'
export const name = title

export function Overlay() {
  const still = useContext(StillContext)
  return (
    <>
      <Cue from={51.7} to={52.9}><h2 className={text.title}>{title}</h2></Cue>
      {channels.map(({ title: channel, body, href, from, to }) => (
        <Cue key={channel} from={from} to={to}>
          <h3 className={text.title}>{href ? <a href={href}>{channel}</a> : channel}</h3>
          <p className={text.body}>{body}</p>
        </Cue>
      ))}
      {!still && <Cue from={68.4} to={70.8}><p className={text.title}>{title}</p></Cue>}
    </>
  )
}
