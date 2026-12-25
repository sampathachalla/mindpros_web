// P09-C01 · Contact Introduction: every letter appears where the light from its
// key arrives in the picture (letters.json is shared with the Blender scene).
// On phones the same text stands below the keyboard.
import { useContext, useEffect, useRef } from 'react'
import { useDeviceProfile } from '../../../../hooks/cinematic/useCinematic'
import { onStory, ss } from '../../story/clock'
import letters from '../../story/letters.json'
import { ITEMS } from '../../story/ways'
import Cue from '../../ui/Cue'
import OnPicture from '../../ui/OnPicture'
import { StillContext } from '../../ui/still'
import text from '../../ui/text.module.css'
import { action, body, eyebrow, title } from './content'
import styles from './styles.module.css'

export const id = 'P09-C01'
export const name = 'Start with the need'
export const picture = 10.9

const FLIGHT = 0.34 // seconds from the key to the letter
const LETTERS = letters.flatMap(({ size, v, letters: row }, line) => row.map(({ c, u, at }) => ({
  c, line, at: at + FLIGHT, style: { left: `${u * 100}%`, top: `${v * 100}%`, fontSize: `${(size / 12.8).toFixed(3)}cqw` },
})))

function Typed() {
  const all = useRef(null)
  const button = useRef(null)
  const spans = useRef([])

  useEffect(() => onStory((T) => {
    const on = 1 - ss(11, 11.35, T)
    all.current.style.opacity = on
    all.current.style.visibility = T > 3 && on > 0.01 ? 'visible' : 'hidden'
    if (T < 3 || on < 0.01) return
    LETTERS.forEach(({ at }, i) => { spans.current[i].style.opacity = ss(at, at + 0.2, T) })
    const ready = ss(9.6, 10, T)
    button.current.style.opacity = ready
    button.current.style.visibility = ready > 0.01 ? 'inherit' : 'hidden'
  }), [])

  return (
    <OnPicture ref={all}>
      <p className="sr-only">{eyebrow}</p>
      <h2 className="sr-only">{title.join(' ')}</h2>
      <p className="sr-only">{body}</p>
      <div aria-hidden="true">
        {LETTERS.map(({ c, line, style }, i) => <span key={i} ref={(el) => { spans.current[i] = el }} className={styles.letter} data-line={line} style={style}>{c}</span>)}
      </div>
      <button ref={button} type="button" className={`${text.action} ${styles.button}`} onClick={ITEMS.F1.open}>{action}</button>
    </OnPicture>
  )
}

export function Overlay() {
  const still = useContext(StillContext)
  const { mobile } = useDeviceProfile()
  if (!still && !mobile) return <Typed />
  return (
    <Cue from={4} to={11.35}>
      <p className={text.eyebrow}>{eyebrow}</p>
      <h2 className={text.title}>{title[0]} <span className={text.blue}>{title[1]}</span></h2>
      <p className={text.body}>{body}</p>
      {!still && <button type="button" className={text.action} onClick={ITEMS.F1.open}>{action}</button>}
    </Cue>
  )
}
