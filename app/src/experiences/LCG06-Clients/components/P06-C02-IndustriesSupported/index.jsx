// P06-C02 · Industries Supported: the four sectors as a list beside the clients.
// The open one follows the signal; choosing another moves the page to its stop.
import { useEffect, useRef, useState } from 'react'
import { goToStop, onStory, ss, story } from '../../story/clock'
import { clientsOf, COLORS, labelOf, SECTORS } from '../../story/film'
import ClientList from '../../ui/ClientList'
import Cue from '../../ui/Cue'
import styles from '../../ui/clients.module.css'
import { heading, intro, text } from './content'

export const id = 'P06-C02'
export const name = heading

const { signal } = story
const FROM = signal.Government + 0.1
const TO = signal.All
const sectorAt = (T) => SECTORS.findLast((s) => T >= signal[s]) ?? SECTORS[0]

export function Overlay({ onAll }) {
  const [now, setNow] = useState(SECTORS[0])
  const list = useRef(null)
  const shade = useRef(null)

  useEffect(() => onStory((T) => {
    setNow(sectorAt(T))
    const opacity = ss(FROM, FROM + 0.4, T) * (1 - ss(TO - 0.4, TO, T))
    list.current.style.opacity = opacity
    shade.current.style.opacity = opacity
    list.current.style.visibility = opacity > 0.01 ? 'visible' : 'hidden'
  }), [])

  return (
    <>
      <Cue from={signal.Industries} to={signal.Government + 0.1} side="bottom">
        <h2 className={styles.title}>{heading}</h2>
        <p className={styles.body}>{intro}</p>
      </Cue>
      <div ref={shade} className={styles.shade} />
      <div ref={list} className={styles.cue}>
        <p className={styles.eyebrow}>{heading}</p>
        <ul className={styles.sectors}>
          {SECTORS.map((sector) => (
            <li key={sector} style={{ '--sector': COLORS[sector] }}>
              <h3><button type="button" aria-expanded={sector === now} onClick={() => goToStop(sector)}>{labelOf(sector)}</button></h3>
              {sector === now && (
                <div className={styles.open}>
                  <p className={styles.body}>{text[sector]}</p>
                  <p className={styles.reader}>{`Clients: ${clientsOf(sector).map((c) => c.name).join(', ')}.`}</p>
                </div>
              )}
            </li>
          ))}
        </ul>
        <button type="button" className={styles.button} onClick={onAll}>View All Clients</button>
      </div>
    </>
  )
}

export const Still = () => (
  <div className={styles.flow}>
    <h2 className={styles.title}>{heading}</h2>
    <p className={styles.body}>{intro}</p>
    {SECTORS.map((sector) => (
      <div key={sector}>
        <h3 style={{ color: COLORS[sector] }}>{labelOf(sector)}</h3>
        <p className={styles.body}>{text[sector]}</p>
        <ClientList sector={sector} />
      </div>
    ))}
  </div>
)
