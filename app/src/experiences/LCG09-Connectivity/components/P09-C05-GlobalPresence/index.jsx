// P09-C05 · Global Presence: the title and the list of offices on the left, their pins
// on the map. An office and its pin answer each other.
import { useContext, useEffect, useRef, useState } from 'react'
import { onStory, ss } from '../../story/clock'
import { MAP } from '../../story/film'
import { offices } from '../../story/offices'
import Cue from '../../ui/Cue'
import { StillContext } from '../../ui/still'
import text from '../../ui/text.module.css'
import OfficePins from './OfficePins'
import styles from './styles.module.css'

export const id = 'P09-C05'
export const name = 'Our Global Presence'
export const picture = MAP

// The offices on the left, each from the moment its pin rises on the map. A click shows the full address.
function List({ lit, onLight, chosen, onChoose }) {
  const items = useRef([])
  useEffect(() => onStory((T) => offices.forEach(({ at }, i) => {
    const { style } = items.current[i]
    const on = ss(at + 0.25, at + 0.7, T)
    style.opacity = on
    style.visibility = on > 0.01 ? 'inherit' : 'hidden'
    style.transform = `translateY(${(1 - on) * 14}px)`
  })), [])

  return (
    <ul className={styles.offices} data-lit={lit >= 0}>
      {offices.map(({ name: office, line, address }, i) => (
        <li key={office} ref={(el) => { items.current[i] = el }} data-own-motion data-lit={lit === i} onPointerEnter={() => onLight(i)} onPointerLeave={() => onLight(-1)} onFocus={() => onLight(i)} onBlur={() => onLight(-1)}>
          <button type="button" className={styles.office} aria-expanded={chosen === i} onClick={() => onChoose(i)}>
            <strong className={styles.name}>{office}</strong>
            <span className={styles.line}>{chosen === i ? address.map((part) => <span key={part}>{part}</span>) : line}</span>
          </button>
        </li>
      ))}
    </ul>
  )
}

const Address = ({ name: office, address }) => (
  <address className={styles.address}>
    <strong className={styles.name}>{office}</strong>
    {address.map((part) => <span key={part}>{part}</span>)}
  </address>
)

export function Overlay() {
  const still = useContext(StillContext)
  const [chosen, setChosen] = useState(-1)
  const [lit, setLit] = useState(-1) // the office that is pointed at, in the list or on the map
  const choose = (i) => setChosen(chosen === i ? -1 : i)
  return (
    <>
      {!still && <OfficePins lit={lit} onLight={setLit} onChoose={choose} />}
      <Cue from={15.6} to={22.5} narrow>
        <p className={text.eyebrow}>OUR LOCATIONS</p>
        <h2 className={text.title}>{name}</h2>
        {!still && <List lit={lit} onLight={setLit} chosen={chosen} onChoose={choose} />}
      </Cue>
      {still && <div className={styles.list}>{offices.map((office) => <Address key={office.name} {...office} />)}</div>}
    </>
  )
}
