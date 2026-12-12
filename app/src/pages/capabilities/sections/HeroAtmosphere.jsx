import { useEffect, useRef } from 'react'

export default function HeroAtmosphere({ reducedMotion }) {
  const rootRef = useRef(null)

  useEffect(() => {
    const root = rootRef.current
    if (!root || reducedMotion) return undefined

    let frame = 0
    let visible = true
    const pointer = { x: 0, y: 0 }
    const target = { x: 0, y: 0 }

    const apply = () => {
      frame = 0
      if (!visible) return
      pointer.x += (target.x - pointer.x) * 0.08
      pointer.y += (target.y - pointer.y) * 0.08
      const rect = root.getBoundingClientRect()
      const travel = Math.max(1, rect.height)
      const scroll = Math.max(-1, Math.min(1, (window.innerHeight * 0.35 - rect.top) / travel))
      root.style.setProperty('--px', pointer.x.toFixed(3))
      root.style.setProperty('--py', pointer.y.toFixed(3))
      root.style.setProperty('--scroll', scroll.toFixed(3))
      if (Math.abs(target.x - pointer.x) > 0.002 || Math.abs(target.y - pointer.y) > 0.002) {
        frame = window.requestAnimationFrame(apply)
      }
    }

    const schedule = () => {
      if (!visible || frame) return
      frame = window.requestAnimationFrame(apply)
    }

    const onPointer = (event) => {
      const rect = root.getBoundingClientRect()
      target.x = ((event.clientX - rect.left) / rect.width - 0.5) * 2
      target.y = ((event.clientY - rect.top) / rect.height - 0.5) * 2
      schedule()
    }

    const onScroll = () => schedule()

    const observer = new IntersectionObserver(
      ([entry]) => {
        visible = entry.isIntersecting
        if (visible) schedule()
      },
      { threshold: 0.08 },
    )

    observer.observe(root)
    window.addEventListener('pointermove', onPointer, { passive: true })
    window.addEventListener('scroll', onScroll, { passive: true })
    schedule()

    return () => {
      observer.disconnect()
      window.removeEventListener('pointermove', onPointer)
      window.removeEventListener('scroll', onScroll)
      if (frame) window.cancelAnimationFrame(frame)
    }
  }, [reducedMotion])

  return (
    <div ref={rootRef} className="cap-atmosphere" aria-hidden="true">
      <div className="cap-layer cap-layer-back" />
      <div className="cap-layer cap-layer-mid" />
      <div className="cap-layer cap-layer-near">
        <span className="cap-orbit cap-orbit-a" />
        <span className="cap-orbit cap-orbit-b" />
      </div>
    </div>
  )
}
