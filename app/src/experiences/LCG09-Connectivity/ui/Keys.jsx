// LCG09 · the keyboard in the picture can be clicked: while it stands still, a
// real button lies on every key that has a scene. On phones the keys are too
// small to touch one by one, so the function keys and the number pad are one button each.
import { useEffect, useRef } from 'react'
import { useDeviceProfile } from '../../../hooks/cinematic/useCinematic'
import anchors from '../story/anchors.json'
import { onStory, ss } from '../story/clock'
import { ITEMS, resting } from '../story/ways'
import OnPicture from './OnPicture'
import styles from './keys.module.css'

const around = (...keys) => {
  const boxes = keys.map((key) => anchors.keys[key])
  const [x, y] = [0, 1].map((i) => Math.min(...boxes.map((b) => b[i])))
  const [right, bottom] = [0, 1].map((i) => Math.max(...boxes.map((b) => b[i] + b[i + 2])))
  return [x, y, right - x, bottom - y]
}
const place = ([x, y, w, h]) => ({ left: `${(x + w / 2) * 100}%`, top: `${(y + h / 2) * 100}%`, width: `${w * 100}%`, height: `${h * 100}%` })

// The four sections: name, the key that opens it, and the part of the keyboard it stands on.
const SECTIONS = [
  ['Global presence', 'SPACE', around('SPACE')],
  ['Contact channels', 'F1', around('F1', 'F4')],
  ['Inquiry guidance', 'NUM1', around('NUM1', 'NUM3', 'NUM4', 'NUMPLUS')],
  ['Contact form', 'ENTER', around('ENTER')],
]

export default function Keys() {
  const { mobile } = useDeviceProfile()
  const layer = useRef(null)
  const tags = useRef(null)

  useEffect(() => onStory((T) => {
    const on = resting(T)
    layer.current.style.visibility = on ? 'visible' : 'hidden'
    tags.current.style.opacity = !on || T > 62 ? 0 : T < 12 ? ss(10.3, 10.7, T) : 1
  }), [])

  return (
    <OnPicture ref={layer} role="group" aria-label="Keyboard: choose a key">
      {mobile
        ? SECTIONS.map(([name, key, box]) => <button key={key} type="button" className={styles.zone} style={place(box)} aria-label={name} onClick={ITEMS[key].open} />)
        : Object.entries(ITEMS).map(([key, { name, open }]) => (
          <button key={key} type="button" className={styles.key} style={place(anchors.keys[key])} aria-label={name} onClick={open}>
            {key !== 'LETTERS' && <span className={styles.name} aria-hidden="true">{name}</span>}
          </button>
        ))}
      <div ref={tags} className={styles.tags} aria-hidden="true">
        {SECTIONS.map(([name, key, [x, y, w, h]]) => <span key={key} data-section={key} style={{ left: `${(x + w / 2) * 100}%`, top: `${(key === 'SPACE' ? y + h : y) * 100}%` }}>{name}</span>)}
      </div>
    </OnPicture>
  )
}
