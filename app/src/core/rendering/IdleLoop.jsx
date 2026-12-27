// Small moving parts while the camera rests: a short loop of pictures laid
// exactly over the part of the scene picture that moves (manifest: idle). It
// runs only while the scene rests on its first picture, and its first picture
// is that resting picture, so starting and stopping shows no jump.
import { useEffect, useRef } from 'react'
import { createPortal } from 'react-dom'
import { subscribeFrame } from '../animation/AnimationManager'
import { loadImage, releaseImage } from '../loading/AssetLoader'
import { pickVariant } from '../responsive/DeviceProfile'
import { getScrollState, onProgress } from '../scrolling/ScrollManager'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import { frameName } from './FrameSequencePlayer'
import { useScene } from './SceneContext'

export default function IdleLoop({ until }) {
  const { config, manifest, stageEl, layout } = useScene()
  const profile = useDeviceProfile()
  const canvasRef = useRef(null)
  const variant = manifest && pickVariant(manifest, profile)
  const idle = variant?.idle
  const show = Boolean(idle && stageEl && layout && !profile.reducedMotion && !profile.saveData)

  useEffect(() => {
    if (!show) return undefined
    const canvas = canvasRef.current
    const controller = new AbortController()
    let pictures = null
    let resting = false
    let near = false
    let drawn = -1
    let began = 0 // the loop starts on its first picture, the resting one
    const update = (p) => {
      resting = p <= until
      canvas.style.opacity = resting && pictures ? 1 : 0
    }
    const off = onProgress(config.sceneId, update)
    // The pictures are loaded once the scene is close to the screen.
    const io = new IntersectionObserver((entries) => {
      const wasNear = near
      near = entries.at(-1).isIntersecting
      if (near && !wasNear) began = performance.now()
      if (!near || wasNear || pictures) return
      Promise.all(Array.from({ length: idle.count }, (_, i) => loadImage(`${variant.baseUrl}${frameName(idle.pattern, i)}`, { signal: controller.signal })))
        .then((list) => {
          if (controller.signal.aborted) return
          pictures = list
          began = performance.now()
          canvas.width = list[0].image.width
          canvas.height = list[0].image.height
          update(getScrollState(config.sceneId).progress)
        })
        .catch(() => {}) // without the loop the still picture stays
    }, { rootMargin: '100% 0px' })
    io.observe(stageEl)
    const offFrame = subscribeFrame(() => {
      if (!pictures || !near || !resting) return
      const index = Math.floor(((performance.now() - began) / 1000) * idle.fps) % idle.count
      if (index === drawn) return
      drawn = index
      canvas.getContext('2d').drawImage(pictures[index].image, 0, 0)
    })
    return () => {
      controller.abort()
      off()
      offFrame()
      io.disconnect()
      pictures?.forEach(({ image }) => releaseImage(image))
    }
  }, [show, idle, variant, stageEl, until, config.sceneId])

  if (!show) return null
  const { x, y, width, height } = layout.rect
  const [x0, y0, x1, y1] = idle.box
  return createPortal(
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className="pointer-events-none absolute opacity-0 transition-opacity duration-150"
      style={{ left: x + x0 * width, top: y + y0 * height, width: (x1 - x0) * width, height: (y1 - y0) * height }}
    />,
    stageEl,
  )
}
