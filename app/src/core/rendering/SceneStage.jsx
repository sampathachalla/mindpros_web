// The full-viewport stage every component and Phase 00 render into. It wires
// the scene's manifest, scroll config and GSAP timeline to the shared engines:
// one ScrollTrigger (only when the scene has scroll distance), one scoped GSAP
// context, and active-scene tracking for releasing other groups' frames.
import { useEffect, useLayoutEffect, useRef } from 'react'
import CinematicRenderer from './CinematicRenderer'
import { useScene } from './SceneContext'
import { useSceneScroll } from '../../hooks/cinematic/useCinematic'
import { createSceneTimeline, disposeSceneTimeline } from '../animation/TimelineManager'
import { isPublishable, setActiveScene } from '../navigation/SceneManager'
import { sceneStats } from '../../devtools/runtimeStats'

export default function SceneStage({ scroll, animation }) {
  const { config, manifest, setStageEl, setLayout } = useScene()
  const stageRef = useRef(null)
  const publishable = isPublishable(manifest)
  const scrollSettings = { ...scroll, distance: scroll?.distance ?? manifest?.scroll?.distance ?? 0 }
  useSceneScroll(config.sceneId, stageRef, scrollSettings, publishable)

  useLayoutEffect(() => {
    if (!publishable || !animation) return undefined
    createSceneTimeline(config.sceneId, stageRef.current, (ctx) => animation({ ...ctx, manifest }))
    return () => disposeSceneTimeline(config.sceneId)
  }, [publishable, animation, config.sceneId, manifest])

  useEffect(() => {
    const el = stageRef.current
    setStageEl(el)
    Object.assign(sceneStats(config.sceneId), {
      groupId: config.lcgId ?? config.sceneId,
      componentId: config.componentId ?? null,
      camera: manifest?.camera ?? manifest?.entry_camera ?? null,
      assetVersion: manifest?.asset_version ?? null,
    })
    if (!el || typeof IntersectionObserver === 'undefined') return undefined
    const io = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting && !el.closest('[data-waiting]')) setActiveScene(config.sceneId)
    }, { threshold: 0.5 })
    io.observe(el)
    return () => io.disconnect()
  }, [config, manifest, setStageEl])

  // Visitors never see an unpublished scene; development shows a labelled frame.
  const visible = publishable || import.meta.env.DEV
  return (
    <div
      ref={stageRef}
      data-scene-stage={config.sceneId}
      className={visible ? 'relative h-[100svh] w-full overflow-hidden bg-[#05070b]' : 'hidden'}
    >
      <CinematicRenderer
        sceneId={config.sceneId}
        manifest={publishable ? manifest : null}
        label={config.name}
        alt={manifest?.alt ?? `${config.name}, MindPROS rendered scene`}
        fit={config.fit}
        focal={config.focal}
        maxCrop={config.maxCrop}
        arrive={config.arrive}
        onLayout={setLayout}
      />
    </div>
  )
}
