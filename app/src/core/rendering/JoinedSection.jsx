// A scene whose first picture is the last picture of the scene before it.
// It lies over the end of that scene and shows once its own scroll starts, so
// the two play as one shot. Reduced motion and unpublished scenes: normal flow.
import { useLayoutEffect, useRef } from 'react'
import { useScene } from './SceneContext'
import { isPublishable } from '../navigation/SceneManager'
import { getScrollState, onProgress } from '../scrolling/ScrollManager'
import { useDeviceProfile } from '../../hooks/cinematic/useCinematic'

export default function JoinedSection({ children, ...props }) {
  const { config, manifest } = useScene()
  const { reducedMotion } = useDeviceProfile()
  const ref = useRef(null)
  const joined = isPublishable(manifest) && !reducedMotion

  useLayoutEffect(() => {
    if (!joined) return undefined
    const el = ref.current
    const show = (p) => {
      el.style.visibility = p > 0 ? 'visible' : 'hidden'
    }
    show(getScrollState(config.sceneId).progress)
    const off = onProgress(config.sceneId, show)
    return () => {
      off()
      el.style.visibility = ''
    }
  }, [joined, config.sceneId])

  return <section ref={ref} {...props} style={joined ? { marginTop: '-100svh' } : undefined}>{children}</section>
}