import { useRef, useState } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useGSAP } from '@gsap/react'
import { PRINCIPLE_COUNT, litCountFromProgress } from './aboutContent'

gsap.registerPlugin(ScrollTrigger, useGSAP)

export default function useAboutStory({ pinRef, mode }) {
  const [lit, setLit] = useState(mode === 'cinematic' ? 1 : PRINCIPLE_COUNT)
  const litRef = useRef(lit)
  litRef.current = lit

  useGSAP(() => {
    if (mode !== 'cinematic' || !pinRef.current) {
      setLit(PRINCIPLE_COUNT)
      return undefined
    }

    const trigger = ScrollTrigger.create({
      id: 'mindpros-about-operating',
      trigger: pinRef.current,
      start: 'top top',
      end: () => `+=${Math.round(window.innerHeight * 1.8)}`,
      pin: true,
      pinSpacing: true,
      scrub: 0.35,
      anticipatePin: 0,
      invalidateOnRefresh: true,
      onUpdate: (self) => {
        const next = litCountFromProgress(self.progress)
        if (next !== litRef.current) setLit(next)
      },
      onRefresh: (self) => {
        setLit(litCountFromProgress(self.progress))
      },
    })

    setLit(litCountFromProgress(trigger.progress))

    const frame = window.requestAnimationFrame(() => {
      ScrollTrigger.refresh()
    })

    return () => {
      window.cancelAnimationFrame(frame)
      trigger.kill()
    }
  }, { dependencies: [mode], revertOnUpdate: true })

  return { lit, litRef }
}
