// LCG03 · the six capabilities by name, each with the symbol printed on its key.
// Pointing at a name raises its key, and pointing at a key lights its name (keyLift.js);
// a click flies the camera into it. The outlines are those of the keys
// (production LCG03 _Group/03_Assembly/Scripts/build_world.py, SIGN; y points down here).
import { useSyncExternalStore } from 'react'
import { KEYS } from '../story/keys'
import styles from './capabilities.module.css'
import { onPoint, pointAt, pointedKey } from './keyLift'
import { visit } from './travel'

const SIGNS = {
  '02A': { line: 'M-1-.9a1 1 0 1 0 2 0a1 1 0 1 0-2 0M-1.9 2.3A1.9 1.9 0 0 1 1.9 2.3M1.8-.4a.7.7 0 1 0 1.4 0a.7.7 0 1 0-1.4 0M3.8 2.1A1.2 1.2 0 0 0 2.19.97M-3.2-.4a.7.7 0 1 0 1.4 0a.7.7 0 1 0-1.4 0M-3.8 2.1A1.2 1.2 0 0 1-2.19.97' },
  '02B': { line: 'M-2.1-2h4.2V.9h-4.2zM-3 1.9h6' },
  '02C': { line: 'M-2-1.2h4v3h-4zM0-1.2v-1.2M-2.8-.4V.7M2.8-.4V.7', dots: 'M0-2.6h0M-.85 0h0M.85 0h0' },
  '02D': { line: 'M-1-2.6h2v1.5h-2zM-3 1.1h2v1.5h-2zM1 1.1h2v1.5h-2zM0-1.1V0M-2 1.1V0h4v1.1' },
  '02E': { line: 'M-2.6-2.3h5.2v1.2h-5.2zM-2.6-.6h5.2V.6h-5.2zM-2.6 1.1h5.2v1.2h-5.2z', dots: 'M-1.6-1.7h0M-.6-1.7h0M-1.6 0h0M-.6 0h0M-1.6 1.7h0M-.6 1.7h0', dot: 0.6 },
  '02F': { line: 'M-2.8-1L0-2.6 2.8-1zM-1.8-.6v2.1M0-.6v2.1M1.8-.6v2.1M-2.8 2.2h5.6' },
}

export default function Capabilities({ withText = false }) {
  const pointed = useSyncExternalStore(onPoint, pointedKey)
  return (
    <ul className={styles.list} data-with-text={withText}>
      {KEYS.map(({ shot, name }, i) => {
        const { line, dots, dot = 0.86 } = SIGNS[shot]
        return (
          <li key={shot}>
            <button
              type="button"
              data-pointed={i === pointed}
              onPointerEnter={(e) => { if (e.pointerType !== 'touch') pointAt(i) }}
              onPointerLeave={() => pointAt(-1)}
              onFocus={(e) => { if (e.currentTarget.matches(':focus-visible')) pointAt(i) }}
              onBlur={() => pointAt(-1)}
              onClick={() => { pointAt(-1); visit(`CHOICE_${shot}`) }}
            >
              <svg viewBox="-4.2 -3.5 8.4 7" aria-hidden="true">
                <path d={line} strokeWidth="0.5" />
                {dots && <path d={dots} strokeWidth={dot} />}
              </svg>
              <span>{name}</span>
            </button>
          </li>
        )
      })}
    </ul>
  )
}
