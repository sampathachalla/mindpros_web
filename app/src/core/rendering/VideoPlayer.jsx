// HTML5 video renderer. mode 'scroll' seeks to progress * duration on the
// shared ticker (one seek in flight at a time); mode 'play' plays once and
// calls onEnded. Always muted and playsInline; no autoplay audio.
// Long-GOP video seeks slowly: use frame sequences for frequent reverse
// scrubbing, and encode scroll-scrubbed video with short keyframe intervals.
import { useEffect, useLayoutEffect, useRef } from 'react'
import { subscribeFrame } from '../animation/AnimationManager'
import { getScrollState } from '../scrolling/ScrollManager'
import { recordDraw, recordError, sceneStats } from '../../devtools/runtimeStats'
import { fitRect } from '../responsive/ViewportManager'
import { useElementSize } from '../../hooks/cinematic/useCinematic'

export default function VideoPlayer({ sceneId, variant, mode = 'scroll', progressSceneId = sceneId, fit = 'smart', focal, maxCrop, onEnded, onLayout }) {
  const boxRef = useRef(null)
  const videoRef = useRef(null)
  const onEndedRef = useRef(onEnded)
  useLayoutEffect(() => {
    onEndedRef.current = onEnded
  }, [onEnded])
  const { width: cw, height: ch } = useElementSize(boxRef)
  const rect = fitRect(cw, ch, variant.width, variant.height, { fit, focal, maxCrop })

  useEffect(() => {
    if (cw && ch) onLayout?.(rect, { width: cw, height: ch })
  }, [cw, ch, rect.x, rect.y, rect.width, rect.height]) // eslint-disable-line

  useEffect(() => {
    const video = videoRef.current
    if (!video) return undefined
    const stats = sceneStats(sceneId)
    Object.assign(stats, { renderer: 'video', mediaWidth: variant.width, mediaHeight: variant.height })
    const fps = variant.fps ?? 30
    const onError = () => recordError(sceneId, `video error ${video.error?.code ?? ''}`)
    video.addEventListener('error', onError)

    if (mode === 'play') {
      const ended = () => onEndedRef.current?.()
      video.addEventListener('ended', ended)
      video.play().catch((e) => recordError(sceneId, `play(): ${e.message}`))
      return () => {
        video.removeEventListener('ended', ended)
        video.removeEventListener('error', onError)
        video.pause()
      }
    }

    let seekStart = 0
    const onSeeked = () => recordDraw(sceneId, performance.now() - seekStart)
    video.addEventListener('seeked', onSeeked)
    const off = subscribeFrame(() => {
      const duration = video.duration
      if (!Number.isFinite(duration) || video.seeking) return
      const { progress } = getScrollState(progressSceneId)
      const t = progress * duration
      if (Math.abs(video.currentTime - t) < 0.5 / fps) return
      seekStart = performance.now()
      video.currentTime = t
      Object.assign(stats, { progress, frame: Math.round(t * fps), totalFrames: Math.round(duration * fps) })
    })
    return () => {
      off()
      video.removeEventListener('seeked', onSeeked)
      video.removeEventListener('error', onError)
    }
  }, [sceneId, progressSceneId, mode, variant])

  return (
    <div ref={boxRef} className="absolute inset-0 overflow-hidden bg-black">
      <video
        ref={videoRef}
        className="block h-full w-full"
        style={{ objectFit: rect.mode === 'cover' ? 'cover' : 'contain' }}
        poster={variant.poster ?? undefined}
        muted
        playsInline
        preload={mode === 'play' ? 'auto' : 'metadata'}
        disablePictureInPicture
        aria-hidden="true"
      >
        {variant.sources?.map((s) => <source key={s.src} src={s.src} type={s.type} />)}
      </video>
    </div>
  )
}
