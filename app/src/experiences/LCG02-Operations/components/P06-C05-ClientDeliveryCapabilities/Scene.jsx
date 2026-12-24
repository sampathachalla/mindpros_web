// P06-C05 · Client delivery capabilities (LCG02). Pinned stage with the live 3D
// draft instead of pictures; scrolling comes from the shared core. three.js is
// loaded, and the 3D view kept, only while the scene is near the screen.
import { lazy, Suspense, useEffect, useRef, useState } from 'react'
import { isPublishable, setActiveScene } from '../../../../core/navigation/SceneManager'
import { useScene } from '../../../../core/rendering/SceneContext'
import { getScrollState, onProgress } from '../../../../core/scrolling/ScrollManager'
import { useDeviceProfile, useSceneScroll } from '../../../../hooks/cinematic/useCinematic'
import { VIEWS } from './animation.gsap'
import { scrollConfig, stillScrollConfig } from './scroll.config'

// If the 3D view cannot load, the text still works.
const CardModel = lazy(() => import('./CardModel').catch(() => ({ default: () => null })))

export default function Scene() {
  const { config, manifest, setStageEl } = useScene()
  const { mobile, reducedMotion } = useDeviceProfile()
  const ref = useRef(null)
  const viewRef = useRef(null)
  const [near, setNear] = useState(false)
  useSceneScroll(config.sceneId, ref, reducedMotion ? stillScrollConfig : scrollConfig, isPublishable(manifest))

  useEffect(() => {
    const el = ref.current
    setStageEl(el)
    const close = new IntersectionObserver((entries) => setNear(entries.at(-1).isIntersecting), { rootMargin: '150% 0px' })
    const on = new IntersectionObserver(([e]) => e.isIntersecting && setActiveScene(config.sceneId), { threshold: 0.5 })
    close.observe(el)
    on.observe(el)
    return () => {
      close.disconnect()
      on.disconnect()
    }
  }, [config.sceneId, setStageEl])

  // The last picture of the scene before fades out under this one.
  useEffect(() => {
    const el = viewRef.current
    if (reducedMotion) {
      el.style.opacity = 1
      return undefined
    }
    const fade = (p) => {
      el.style.opacity = Math.min(1, p / 0.03)
    }
    fade(getScrollState(config.sceneId).progress)
    return onProgress(config.sceneId, fade)
  }, [config.sceneId, reducedMotion])

  return (
    <div ref={ref} data-scene-stage={config.sceneId} className="relative h-[100svh] w-full overflow-hidden">
      <div ref={viewRef} role="img" aria-label={manifest?.alt} className="absolute inset-0 bg-[#010102]">
        {near && (
          <Suspense fallback={null}>
            <CardModel phone={mobile} still={reducedMotion ? VIEWS[2].rest : undefined} />
          </Suspense>
        )}
      </div>
    </div>
  )
}
