// LCG07 · MON-01 on the desk's left monitor, and the still picture of P05-C01
// for reduced motion and devices without WebGL.
import { useEffect, useId, useRef } from 'react'
import { subscribeFrame } from '../../core/animation/AnimationManager'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import { idleSeconds, lightAt, SCREEN, SEGMENTS } from './facade'
import { COLORS } from './group.config'

const LINES = SEGMENTS.map(([x0, y0, x1, y1]) => `M${x0} ${y0}L${x1} ${y1}`).join('')
const LIGHTS = lightAt(0)

export default function GovernmentWallpaper({ lettering = true, className }) {
  const { reducedMotion } = useDeviceProfile()
  const ref = useRef(null)
  const glow = useId()

  useEffect(() => {
    if (reducedMotion) return undefined
    const lights = [...ref.current.querySelectorAll('circle')]
    let visible = true
    const io = new IntersectionObserver(([entry]) => { visible = entry.isIntersecting })
    io.observe(ref.current)
    const off = subscribeFrame(() => {
      if (!visible) return
      lightAt(idleSeconds()).forEach(({ x, y, alpha }, i) => {
        lights[i].setAttribute('transform', `translate(${x} ${y})`)
        lights[i].setAttribute('opacity', alpha)
      })
    })
    return () => {
      off()
      io.disconnect()
    }
  }, [reducedMotion])

  return (
    <svg ref={ref} className={className} viewBox={`0 0 ${SCREEN.width} ${SCREEN.height}`} width="100%" height="100%" aria-hidden="true">
      <defs>
        <radialGradient id={glow}>
          <stop offset="0" stopColor="#fff3d6" />
          <stop offset="0.25" stopColor={COLORS.gold} stopOpacity="0.8" />
          <stop offset="1" stopColor={COLORS.gold} stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect width={SCREEN.width} height={SCREEN.height} fill={COLORS.midnight} />
      <path d={LINES} fill="none" stroke={COLORS.gold} strokeWidth="2.7" strokeLinecap="round" />
      {LIGHTS.map((_, i) => <circle key={i} r="22" fill={`url(#${glow})`} opacity="0" />)}
      {lettering && (
        <g textAnchor="middle" fontFamily="var(--font-display)">
          <text x="288" y="168" fill={COLORS.white} fontSize="50" fontWeight="600" letterSpacing="5">GOVERNMENT</text>
          <text x="288" y="216" fill={COLORS.silver} fontSize="28">Technology Services</text>
        </g>
      )}
    </svg>
  )
}
