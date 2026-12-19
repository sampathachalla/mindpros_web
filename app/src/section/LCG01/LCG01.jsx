import { lazy, Suspense, useCallback, useLayoutEffect, useRef, useState } from 'react'
import CinematicErrorBoundary from '../../components/cinematic/CinematicErrorBoundary'
import CinematicLoader from '../../components/cinematic/CinematicLoader'
import useMediaQuery from '../../hooks/cinematic/useMediaQuery'
import { lcg01Config } from './LCG01Config'
import LCG01Content from './LCG01Content'
import { progressForFrame, scrollTravelVh, seekPlayhead } from './LCG01Playhead'
import useLCG01Timeline from './LCG01Timeline'
import './LCG01.css'

const InspectionViewer = import.meta.env.DEV ? lazy(() => import('./LCG01Viewer')) : null
const ScrollInspector = import.meta.env.DEV ? lazy(() => import('./LCG01ScrollInspector')) : null
const LCG01Canvas = lazy(() => import('./LCG01Canvas'))

function LCG01Stage({ id, inspection, inspectScroll }) {
  const section = useRef(null)
  const stage = useRef(null)
  const playheadRef = useRef(seekPlayhead({}, 0))
  const reportFrameRef = useRef(null)
  const invalidateStageRef = useRef(null)
  const updateTextRef = useRef(null)
  const wasAnimatedRef = useRef(false)
  const pausedViewportRef = useRef(null)
  const [ready, setReady] = useState(false)
  const [failed, setFailed] = useState(false)
  const [contextLost, setContextLost] = useState(false)
  const reducedMotion = useMediaQuery('(prefers-reduced-motion: reduce)')
  const shortViewport = useMediaQuery(lcg01Config.responsive.staticQuery)
  const compact = useMediaQuery(lcg01Config.responsive.compactQuery)
  const layout = compact ? 'compact' : 'wide'
  const animated = !failed && (inspection || (lcg01Config.rendering.quality !== 'static' && !reducedMotion && !shortViewport))
  const handleReady = useCallback(() => setReady(true), [])
  const handleContextLost = useCallback(() => setContextLost(true), [])
  const handleContextRestored = useCallback(() => setContextLost(false), [])
  const handleCanvasUnmount = useCallback(() => {
    setReady(false)
    setContextLost(false)
  }, [])
  const handleUnavailable = useCallback((error) => {
    if (import.meta.env.DEV && error instanceof Error) console.error('LCG01 rendering failed', error)
    setFailed(true)
  }, [])

  const seekProgress = useCallback((progress) => {
    const previous = playheadRef.current
    if (progress === previous.progress) return
    seekPlayhead(previous, progress)
    updateTextRef.current?.(previous)
    invalidateStageRef.current?.()
  }, [])

  useLayoutEffect(() => {
    const enabled = Boolean(animated)
    if (failed || reducedMotion) pausedViewportRef.current = null
    if (!enabled && wasAnimatedRef.current && shortViewport && !failed && !reducedMotion) {
      const { progress } = playheadRef.current
      if (progress > 0 && progress < 1) {
        pausedViewportRef.current = { progress, hash: window.location.hash }
      }
    } else if (enabled && !wasAnimatedRef.current && pausedViewportRef.current) {
      const { progress, hash } = pausedViewportRef.current
      if (hash === window.location.hash) {
        const start = section.current.getBoundingClientRect().top + window.scrollY
        const travel = section.current.offsetHeight - stage.current.offsetHeight
        window.scrollTo({ top: start + travel * progress, behavior: 'instant' })
        seekProgress(progress)
      }
      pausedViewportRef.current = null
    }
    wasAnimatedRef.current = enabled
  }, [animated, failed, reducedMotion, seekProgress, shortViewport])

  useLCG01Timeline({ section, stage, enabled: Boolean(animated && !inspection), seekProgress })

  const seekInspection = useCallback((frame) => seekProgress(progressForFrame(frame)), [seekProgress])

  return (
    <section
      id={id}
      ref={section}
      aria-label="MindPROS"
      className="lcg01 -mx-6 -mt-12 lg:-mx-12 2xl:-mx-20"
      data-animated={Boolean(animated)}
      data-layout={layout}
      data-inspecting={Boolean(inspection)}
      style={{ '--lcg01-scroll': `${scrollTravelVh}svh` }}
    >
      <div className="lcg01-stage" ref={stage}>
        <div className="lcg01-visual">
          <img className="lcg01-poster" src={lcg01Config.assets.fallbackImage} alt="" fetchPriority="high" />
          {animated && (
            <div className="lcg01-canvas" aria-hidden="true" data-ready={ready && !contextLost}>
              <CinematicErrorBoundary onError={handleUnavailable} fallback={null}>
                <Suspense fallback={null}>
                  <LCG01Canvas
                    playheadRef={playheadRef}
                    invalidateStageRef={invalidateStageRef}
                    onReady={handleReady}
                    inspection={inspection}
                    reportFrameRef={inspectScroll ? reportFrameRef : undefined}
                    layout={layout}
                    onContextLost={handleContextLost}
                    onContextRestored={handleContextRestored}
                    onUnmount={handleCanvasUnmount}
                  />
                </Suspense>
              </CinematicErrorBoundary>
            </div>
          )}
        </div>
        {animated && (!ready || contextLost) && <CinematicLoader className="lcg01-loading" />}
        <LCG01Content animated={animated} playheadRef={playheadRef} updateTextRef={updateTextRef} />
        {inspection && <inspection.Controls ready={ready && !failed} failed={failed} seek={seekInspection}
          clips={inspection.clips} stats={inspection.stats} camera={inspection.camera} setCamera={inspection.setCamera} />}
        {inspectScroll && ScrollInspector && (
          <Suspense fallback={null}>
            <ScrollInspector reportFrameRef={reportFrameRef} playheadRef={playheadRef} />
          </Suspense>
        )}
      </div>
    </section>
  )
}

export default function LCG01({ id }) {
  const mode = import.meta.env.DEV ? new URLSearchParams(window.location.search).get('lcg01-viewer') : null
  if (InspectionViewer && mode === '1') {
    return (
      <Suspense fallback={<section id={id} className="lcg01"><LCG01Content animated={false} /></section>}>
        <InspectionViewer id={id} Stage={LCG01Stage} />
      </Suspense>
    )
  }
  return <LCG01Stage id={id} inspectScroll={mode === 'scroll'} />
}
