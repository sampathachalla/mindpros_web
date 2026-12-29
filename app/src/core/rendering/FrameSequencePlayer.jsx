// Canvas player for rendered frame sequences, scrubbed by scroll progress.
// targetFrame = round(progress * (totalFrames - 1)), clamped. Frames stream in
// around the target (direction-aware), live in a bounded LRU cache, and the
// nearest decoded frame is drawn while the exact one loads. Draws happen on the
// shared gsap ticker and only when something changed.
// A variant with "video" plays the same pictures from scroll video; a browser
// that cannot play it gets the pictures, and so does ?media=pictures.
import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { subscribeFrame } from '../animation/AnimationManager'
import FrameCache from '../loading/FrameCache'
import FramePreloader from '../loading/PreloadManager'
import VideoPreloader, { loadEarly, pickCodec } from '../loading/VideoPreloader'
import { frameCacheBudgetBytes } from '../responsive/DeviceProfile'
import { cappedDPR, fitRect } from '../responsive/ViewportManager'
import { clamp01, getScrollState, onProgress } from '../scrolling/ScrollManager'
import { registerRelease } from '../navigation/SceneManager'
import { recordDraw, recordError, sceneStats } from '../../devtools/runtimeStats'

// "frames/frame_{index:04}.webp" -> "frames/frame_0012.webp"
export function frameName(pattern, index) {
  return pattern.replace(/\{index(?::(\d+))?\}/, (_, pad) => String(index).padStart(Number(pad ?? 0), '0'))
}

const fileUrl = (variant, pattern, i) => `${variant.baseUrl}${frameName(pattern, i)}${variant.version ? `?v=${encodeURIComponent(variant.version)}` : ''}`
const videoOf = (variant) => (new URLSearchParams(window.location.search).get('media') === 'pictures' ? null : variant.video)

// Loads the start of a scene's video before the scene opens; nothing is decoded yet.
export async function loadStart(variant, files = 2) {
  const video = videoOf(variant)
  const codec = video && await pickCodec(video, variant)
  if (codec) loadEarly(Array.from({ length: files }, (_, i) => fileUrl(variant, codec.pattern, i)))
}

// 'pace' (optional, in the manifest) lists [scroll progress, share of the pictures] pairs, so a move can slow down.
export function targetFrameFor(progress, totalFrames, pace) {
  if (!(totalFrames > 0)) return 0
  return Math.min(totalFrames - 1, Math.max(0, Math.round(along(pace, clamp01(progress)) * (totalFrames - 1))))
}

function along(pace, x, from = 0, to = 1) {
  if (!pace) return x
  const i = Math.max(1, pace.findIndex((p) => x <= p[from]))
  const [a, b] = [pace[i - 1], pace[i]]
  return a[to] + (b[to] - a[to]) * ((x - a[from]) / (b[from] - a[from]))
}

// The scroll progress at which a share of the pictures has played.
export const progressAt = (share, pace) => along(pace, share, 1, 0)

export default function FrameSequencePlayer({
  sceneId,
  variant, // { width, height, count, pattern, start, baseUrl, poster }
  progressSceneId = sceneId,
  fit = 'smart',
  focal,
  maxCrop,
  arrive, // { from, fit, focal }: the framing slides to this one between picture 'from' (0..1) and the last
  maxDPR = 2,
  firstFrame = 0,
  lastFrame,
  onLayout,
}) {
  const canvasRef = useRef(null)
  const [posterVisible, setPosterVisible] = useState(true)
  const onLayoutRef = useRef(onLayout)
  useLayoutEffect(() => {
    onLayoutRef.current = onLayout
  }, [onLayout])
  const fx = focal?.x ?? 0.5
  const fy = focal?.y ?? 0.5
  const total = Math.max(0, (lastFrame ?? variant.count - 1) - firstFrame + 1)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas || !total) return undefined
    const ctx = canvas.getContext('2d', { alpha: false })
    const stats = sceneStats(sceneId)
    Object.assign(stats, { renderer: 'frames', totalFrames: total, mediaWidth: variant.width, mediaHeight: variant.height })

    const frameBytes = variant.width * variant.height * 4
    const budget = frameCacheBudgetBytes()
    const video = videoOf(variant)
    // Video needs room for two of its files; with little memory its pictures are kept smaller.
    const least = video ? video.chunk * 2 : 8
    const small = video ? Math.min(1, Math.sqrt(budget / (frameBytes * least))) : 1
    const keptWidth = Math.floor(variant.width * small)
    const keptHeight = Math.floor(variant.height * small)
    const cache = new FrameCache({ label: sceneId, maxBytes: budget, maxFrames: Math.max(least, Math.floor(budget / (keptWidth * keptHeight * 4))) })
    const start = (variant.start ?? 0) + firstFrame
    let dirty = true
    let drawn = -1
    let target = targetFrameFor(getScrollState(progressSceneId).progress, total, variant.pace)
    let rect = null
    let endRect = null
    let cssSize = { width: 0, height: 0 }
    let posterHidden = false

    const onLoaded = (i) => {
      if (i === target || drawn !== target) dirty = true
    }
    let preloader = null
    let disposed = false
    const playPictures = () => {
      preloader = new FramePreloader({
        urlFor: (i) => fileUrl(variant, variant.pattern, start + i),
        cache,
        total,
        onLoaded,
        onError: (i, error) => recordError(sceneId, `frame ${start + i}: ${error.message}`),
      })
      preloader.request(target, 1)
    }
    const playVideo = (codec) => {
      preloader = new VideoPreloader({
        codec,
        chunk: video.chunk,
        urlFor: (file) => fileUrl(variant, codec.pattern, file),
        cache,
        total,
        first: firstFrame,
        resize: small < 1 ? { resizeWidth: keptWidth, resizeHeight: keptHeight, resizeQuality: 'high' } : {},
        onLoaded,
        onFail: (error) => {
          console.warn(`${sceneId}: the video failed, showing pictures.`, error)
          recordError(sceneId, `video: ${error.message}`)
          playPictures()
        },
      })
      preloader.request(target, 1)
    }

    const resize = () => {
      const box = canvas.parentElement.getBoundingClientRect()
      const dpr = cappedDPR(maxDPR)
      cssSize = { width: box.width, height: box.height }
      canvas.width = Math.max(1, Math.round(box.width * dpr))
      canvas.height = Math.max(1, Math.round(box.height * dpr))
      canvas.style.width = `${box.width}px`
      canvas.style.height = `${box.height}px`
      rect = fitRect(box.width, box.height, variant.width, variant.height, { fit, focal: { x: fx, y: fy }, maxCrop })
      endRect = arrive ? fitRect(box.width, box.height, variant.width, variant.height, arrive) : null
      onLayoutRef.current?.(rect, cssSize)
      Object.assign(stats, { canvasWidth: canvas.width, canvasHeight: canvas.height })
      dirty = true
    }
    const ro = new ResizeObserver(resize)
    ro.observe(canvas.parentElement)
    resize()

    const setTarget = (progress, direction) => {
      const next = targetFrameFor(progress, total, variant.pace)
      stats.progress = progress
      if (next !== target) {
        target = next
        dirty = true
      }
      preloader?.request(target, direction)
    }
    const offProgress = onProgress(progressSceneId, setTarget)
    if (video) {
      pickCodec(video, variant).then((codec) => {
        if (disposed) return
        if (codec) playVideo(codec)
        else playPictures()
      })
    } else playPictures()

    const offFrame = subscribeFrame(() => {
      if (!dirty || !rect) return
      const index = cache.nearest(target)
      if (index < 0) return
      const t0 = performance.now()
      const entry = cache.get(index)
      const dpr = canvas.width / Math.max(1, cssSize.width)
      ctx.fillStyle = '#000'
      ctx.fillRect(0, 0, canvas.width, canvas.height)
      const at = arrive ? clamp01((index / (total - 1) - arrive.from) / (1 - arrive.from)) : 0
      const slide = at * at * (3 - 2 * at)
      const [x, y, width, height] = ['x', 'y', 'width', 'height'].map((k) => rect[k] + (slide ? (endRect[k] - rect[k]) * slide : 0))
      ctx.drawImage(entry.image, x * dpr, y * dpr, width * dpr, height * dpr)
      drawn = index
      dirty = index !== target
      recordDraw(sceneId, performance.now() - t0)
      Object.assign(stats, { frame: start + index, place: { x, y, width, height }, loadedAssets: cache.stats().frames, decodedBytes: cache.stats().bytes })
      if (!posterHidden) {
        posterHidden = true
        setPosterVisible(false)
      }
    })

    const offRelease = registerRelease(sceneId, () => {
      cache.clear()
      drawn = -1
      dirty = true
    })

    return () => {
      disposed = true
      offFrame()
      offProgress()
      offRelease()
      ro.disconnect()
      preloader?.dispose()
      cache.dispose()
    }
  }, [sceneId, progressSceneId, variant, total, firstFrame, fit, fx, fy, maxCrop, arrive, maxDPR])

  return (
    <div className="absolute inset-0 overflow-hidden bg-black">
      <canvas ref={canvasRef} className="block" aria-hidden="true" />
      {posterVisible && variant.poster && (
        <img src={variant.poster} alt="" className="absolute inset-0 h-full w-full object-contain" decoding="async" />
      )}
    </div>
  )
}
