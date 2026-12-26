// P09-C05 · Global Presence: the title, and a label at every office of the pin
// map. A click on a label shows the full address.
import { useContext, useEffect, useRef, useState } from 'react'
import anchors from '../../story/anchors.json'
import { clamp, mix, onStory, ss } from '../../story/clock'
import { fps } from '../../story/film'
import { offices } from '../../story/offices'
import Cue from '../../ui/Cue'
import OnPicture from '../../ui/OnPicture'
import { StillContext } from '../../ui/still'
import text from '../../ui/text.module.css'
import styles from './styles.module.css'

export const id = 'P09-C05'
export const name = 'Our Global Presence'
export const picture = 22

const [FIRST] = anchors.offices[0]
const LAST = anchors.offices.length - 1

function Labels({ chosen, onChoose }) {
  const labels = useRef([])
  useEffect(() => onStory((T) => {
    const f = clamp(T * fps - FIRST, 0, LAST)
    const low = Math.floor(f)
    const [a, b] = [anchors.offices[low][1], anchors.offices[Math.min(LAST, low + 1)][1]]
    offices.forEach(({ at }, i) => {
      const { style } = labels.current[i]
      const on = ss(at + 0.25, at + 0.6, T) * (1 - ss(22.1, 22.45, T))
      style.opacity = on
      style.visibility = on > 0.01 ? 'visible' : 'hidden'
      style.left = `${mix(a[i][0], b[i][0], f - low) * 100}%`
      style.top = `${mix(a[i][1], b[i][1], f - low) * 100}%`
    })
  }), [])

  return (
    <OnPicture>
      {offices.map(({ name: office, line, side }, i) => (
        <button key={office} ref={(el) => { labels.current[i] = el }} type="button" className={styles.label} data-side={side} aria-pressed={chosen === i} onClick={() => onChoose(chosen === i ? -1 : i)}>
          <strong className={styles.name}>{office}</strong>
          <span className={styles.line}>{line}</span>
        </button>
      ))}
    </OnPicture>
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
  return (
    <>
      <Cue from={15.6} to={22.5} top>
        <p className={text.eyebrow}>OUR LOCATIONS</p>
        <h2 className={text.title}>{name}</h2>
        {!still && <div aria-live="polite">{chosen >= 0 && <Address {...offices[chosen]} />}</div>}
      </Cue>
      {still
        ? <div className={styles.list}>{offices.map((office) => <Address key={office.name} {...office} />)}</div>
        : <Labels chosen={chosen} onChoose={setChosen} />}
    </>
  )
}
