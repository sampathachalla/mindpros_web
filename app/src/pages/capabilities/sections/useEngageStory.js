import { useCallback, useRef, useState } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useGSAP } from '@gsap/react'
import { STAGE_COUNT, progressForStage, stageFromProgress } from '../capabilitiesContent'

gsap.registerPlugin(ScrollTrigger, useGSAP)

function wrapStage(stageIndex) {
  return ((stageIndex % STAGE_COUNT) + STAGE_COUNT) % STAGE_COUNT
}

export default function useEngageStory({ pinRef, mode }) {
  const [activeStage, setActiveStage] = useState(0)
  const triggerRef = useRef(null)
  const modeRef = useRef(mode)
  modeRef.current = mode

  useGSAP(() => {
    if (mode !== 'cinematic' || !pinRef.current) return undefined

    const trigger = ScrollTrigger.create({
      id: 'mindpros-capabilities-engage',
      trigger: pinRef.current,
      start: 'top top',
      end: () => `+=${Math.round(window.innerHeight * 3.6)}`,
      pin: true,
      pinSpacing: true,
      scrub: 0.4,
      anticipatePin: 0,
      invalidateOnRefresh: true,
      onUpdate: (self) => {
        setActiveStage(stageFromProgress(self.progress))
      },
      onRefresh: (self) => {
        setActiveStage(stageFromProgress(self.progress))
      },
    })

    triggerRef.current = trigger
    setActiveStage(stageFromProgress(trigger.progress))

    const frame = window.requestAnimationFrame(() => {
      ScrollTrigger.refresh()
    })

    return () => {
      window.cancelAnimationFrame(frame)
      trigger.kill()
      triggerRef.current = null
    }
  }, { dependencies: [mode], revertOnUpdate: true })

  const goToStage = useCallback((stageIndex) => {
    const next = wrapStage(stageIndex)
    setActiveStage(next)

    if (modeRef.current !== 'cinematic') return

    const trigger = triggerRef.current ?? ScrollTrigger.getById('mindpros-capabilities-engage')
    if (!trigger) return

    const y = trigger.start + (trigger.end - trigger.start) * progressForStage(next)
    window.scrollTo({
      top: y,
      behavior: modeRef.current === 'reduced' ? 'auto' : 'smooth',
    })
  }, [])

  return { activeStage, goToStage }
}
