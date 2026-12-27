// LCG03 + LCG04 · the way back after a link or an overview button. It stays on
// screen while the visitor is in the part they opened, and goes when they leave it.
import { useEffect, useRef, useState } from 'react'
import { subscribeFrame } from '../../../core/animation/AnimationManager'
import { currentVisit, forgetVisit, goBack } from './travel'
import styles from './controls.module.css'
import Arrow from '../../../components/Arrow'

const AWAY = 1500 // ms outside the opened part before the visit is over

export default function Back({ onStage }) {
  const [name, setName] = useState(null)
  const left = useRef(0)
  const shown = useRef(null)
  useEffect(() => {
    let wait = 0
    return subscribeFrame((_, ms) => {
      wait += ms
      if (wait < 150) return
      const back = currentVisit(onStage)?.back ?? null
      left.current = back ? 0 : left.current + wait
      wait = 0
      if (back !== shown.current) {
        // A visit that was seen and then left for good is forgotten.
        if (!back && left.current < AWAY) return
        if (!back) forgetVisit()
        shown.current = back
        setName(back)
      }
    })
  }, [onStage])
  if (!name) return null
  return <button type="button" className={styles.back} onClick={goBack}><Arrow to="left" /> Back to {name}</button>
}
