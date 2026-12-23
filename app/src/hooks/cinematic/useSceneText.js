// Drives a scene's HTML text with the same scroll progress as its pictures.
// createTimeline({ gsap, scope }) returns a paused timeline one unit long, so a
// position on it is a scroll position. Reduced motion shows all text at once.
import { useLayoutEffect, useRef } from 'react'
import { getGSAP } from '../../core/animation/GSAPController'
import { isPublishable } from '../../core/navigation/SceneManager'
import { useScene } from '../../core/rendering/SceneContext'
import { getScrollState, onProgress } from '../../core/scrolling/ScrollManager'
import { useDeviceProfile } from './useCinematic'

const JUMP = 0.12 // a bigger step is a jump: go there directly, without playing the skipped text

export function useSceneText(createTimeline) {
  const { config, manifest, stageEl } = useScene()
  const { reducedMotion } = useDeviceProfile()
  const ref = useRef(null)
  const visible = !!stageEl && isPublishable(manifest)

  useLayoutEffect(() => {
    if (!visible || reducedMotion) return undefined
    const { gsap } = getGSAP()
    let off
    const ctx = gsap.context(() => {
      const timeline = createTimeline({ gsap, scope: ref.current })
      timeline.progress(getScrollState(config.sceneId).progress)
      off = onProgress(config.sceneId, (p) => {
        if (Math.abs(p - timeline.progress()) > JUMP) {
          gsap.killTweensOf(timeline)
          timeline.progress(p)
        } else {
          gsap.to(timeline, { progress: p, duration: 0.3, ease: 'power2.out', overwrite: true })
        }
      })
    }, ref)
    return () => {
      off?.()
      ctx.revert()
    }
  }, [visible, reducedMotion, config.sceneId, createTimeline])

  return { ref, visible, stageEl }
}