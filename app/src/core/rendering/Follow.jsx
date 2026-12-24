// Lays a scene over the end of the scene before it. The scene starts on the
// picture the one before stopped on, so it stays hidden while it moves up the
// page and shows at its own first scroll step: no edge slides past.
// Reduced motion has no pinned scenes, so they simply follow each other there.
import { useEffect, useRef } from 'react'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'
import { setActiveScene } from '../navigation/SceneManager'
import { getScrollState, onProgress } from '../scrolling/ScrollManager'

export default function Follow({ sceneId, children }) {
  const { reducedMotion } = useDeviceProfile()
  const ref = useRef(null)

  useEffect(() => {
    if (reducedMotion) return undefined
    const el = ref.current
    const show = (p) => {
      el.toggleAttribute('data-waiting', !(p > 0))
      if (p > 0 && p < 1) setActiveScene(sceneId)
    }
    show(getScrollState(sceneId).progress)
    const off = onProgress(sceneId, show)
    return () => {
      off()
      el.removeAttribute('data-waiting')
    }
  }, [sceneId, reducedMotion])

  return (
    <div ref={ref} className={reducedMotion ? undefined : 'relative -mt-[100svh]'} data-waiting={reducedMotion ? undefined : ''}>
      {children}
    </div>
  )
}
