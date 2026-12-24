// PHASE00 · Entering the PC on phones. The desk pictures are wide and the PC
// overview is upright there, so the last desk picture blends into the first inside
// picture, both standing still. On computers the two are the same picture.
import { useEffect, useRef } from 'react'
import { frameName } from '../../core/rendering/FrameSequencePlayer'
import { pickVariant } from '../../core/responsive/DeviceProfile'
import { fitRect } from '../../core/responsive/ViewportManager'
import { getScrollState, onProgress } from '../../core/scrolling/ScrollManager'
import { useDeviceProfile, useSceneManifest, useSceneScroll } from '../../hooks/cinematic/useCinematic'
import { forPhone, overviewConfig } from './pcScenes.config'
import { workstationConfig } from './workstation.config'

const SCENE = 'PC-ENTRANCE'
const insideConfig = forPhone(overviewConfig)
const SCROLL = { distance: '40vh', pin: true, scrub: true }

const url = (variant, index) => `${variant.baseUrl}${frameName(variant.pattern, index)}${variant.version ? `?v=${encodeURIComponent(variant.version)}` : ''}`

export default function PcEntrance() {
  const profile = useDeviceProfile()
  const { manifest: deskManifest } = useSceneManifest(workstationConfig.sceneId)
  const { manifest: insideManifest } = useSceneManifest(overviewConfig.sceneId)
  const desk = deskManifest && pickVariant(deskManifest, profile)
  const inside = insideManifest && pickVariant(insideManifest, profile)
  const ready = profile.mobile && !profile.reducedMotion && desk?.type === 'frames' && inside?.type === 'frames'
  const root = useRef(null)
  const stage = useRef(null)
  const deskRef = useRef(null)
  const insideRef = useRef(null)
  useSceneScroll(SCENE, stage, SCROLL, ready)

  useEffect(() => {
    if (!ready) return undefined
    // Each picture lies exactly where its own scene shows it.
    const place = (img, variant, config) => {
      const { x, y, width, height } = fitRect(stage.current.clientWidth, stage.current.clientHeight, variant.width, variant.height, config)
      Object.assign(img.style, { left: `${x}px`, top: `${y}px`, width: `${width}px`, height: `${height}px` })
    }
    const size = new ResizeObserver(() => {
      place(deskRef.current, desk, workstationConfig)
      place(insideRef.current, inside, insideConfig)
    })
    size.observe(stage.current)
    const blend = (p) => {
      root.current.toggleAttribute('data-waiting', !(p > 0))
      insideRef.current.style.opacity = p * p * (3 - 2 * p)
    }
    blend(getScrollState(SCENE).progress)
    const off = onProgress(SCENE, blend)
    return () => {
      size.disconnect()
      off()
    }
  }, [ready, desk, inside])

  if (!ready) return null
  return (
    <section ref={root} className="mp-pc-entrance" data-waiting="" aria-hidden="true">
      <div ref={stage} className="relative h-[100svh] w-full overflow-hidden bg-black">
        <img ref={deskRef} src={url(desk, (desk.start ?? 0) + desk.count - 1)} alt="" className="mp-entrance-picture" />
        <img ref={insideRef} src={url(inside, inside.start ?? 0)} alt="" className="mp-entrance-picture" />
      </div>
    </section>
  )
}
